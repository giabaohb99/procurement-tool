"""Ô gõ tự do của màn *Tra theo thuộc tính* (duoc-CR-915): *nắp cổ 28 đỏ*, *nhãn 0,5 lít*, *thùng 480x400*.

Câu gõ được tách thành các ĐIỀU KIỆN, mã phải khớp MỌI điều kiện. Mỗi điều kiện khớp bằng một trong ba đường: giá trị thuộc tính đã
khai, phân loại hàng, hoặc chữ trong mã và tên (rất nhiều mã chỉ ghi đặc điểm trong tên, chưa khai thuộc tính).

  * `cổ 28`: chữ đầu là tên thuộc tính nên giá trị sau nó chỉ xét ở thuộc tính đó.
  * `500ml`, `0,5 lít`: số kèm đơn vị, đổi về đơn vị gốc rồi so với mọi thuộc tính số cùng nhóm đo.
  * `480x400`, `48x40cm`: mỗi số phải có ở một thuộc tính chiều dài.
  * chữ thường (`đỏ`, `hdpe`): khớp đầu một từ của lựa chọn. Gõ có dấu thì so có dấu.

Không đọc CSDL ở đây: thuộc tính, đơn vị, phân loại do nơi gọi nạp sẵn nên số truy vấn không theo số chữ gõ.
"""
import re
from dataclasses import dataclass, field
from decimal import Decimal

from sqlalchemy import and_, case, exists, literal, or_

from app.core.product_codes import AttributeDataType, AttributeSourceType
from app.core.text_fold import fold
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.item_role_filter import SEARCH_MAX_WORDS, build_search_condition
from app.modules.product.model import Product

from .model import AttributeValue
from .unit_conversion import round_half_up

_NUMBER = r"\d{1,9}(?:[.,]\d{1,4})*"
_MEASURE = re.compile(rf"^({_NUMBER})([a-z]+\d?)?$")
_SIZE = re.compile(rf"^({_NUMBER}(?:[x*]{_NUMBER})+)([a-z]+)?$")
_THOUSANDS = re.compile(r"^\d{1,3}(?:\.\d{3})+$")
_UNIT_ALIASES = {"l": "lit", "gr": "gram", "g": "gram"}


@dataclass
class KeywordTerm:
    """Một điều kiện của câu gõ. `attribute` là khớp thuộc tính (dùng để xếp mã khớp lên trước), `text` là khớp chữ hay phân loại."""
    label: str
    attribute: list = field(default_factory=list)
    text: list = field(default_factory=list)


def _to_number(raw: str) -> Decimal | None:
    """`0,5` và `0.5` là nửa, `1.000` là một nghìn; nhiều dấu lẻ như `1.2.3` thì không phải số."""
    clean = raw.replace(".", "") if _THOUSANDS.match(raw) else raw.replace(",", ".")
    return Decimal(clean) if clean.count(".") <= 1 else None


def _value_exists(*conditions):
    return exists().where(AttributeValue.source_type == AttributeSourceType.PRODUCT, AttributeValue.source_id == Product.id, *conditions)


class KeywordParser:
    def __init__(self, attributes: list[dict], units: list[Unit], groups: list[ItemGroup]):
        self.attributes, self.groups = attributes, groups
        self.units_by_id = {u.id: u for u in units}
        self.units_by_name: dict[str, Unit] = {}
        for unit in units:
            if unit.factor_to_base:
                for name in (unit.name, unit.symbol):
                    if name:
                        self.units_by_name.setdefault(fold(name).strip(), unit)

    def _unit(self, word: str | None) -> Unit | None:
        if not word:
            return None
        return self.units_by_name.get(word) or self.units_by_name.get(_UNIT_ALIASES.get(word, ""))

    def _number_matches(self, number: Decimal, unit: Unit | None, attributes: list[dict]) -> list:
        found = []
        for attr in attributes:
            if attr["data_type"] != AttributeDataType.NUMBER:
                continue
            value = number
            if unit is not None:
                base = self.units_by_id.get(attr["unit_id"])
                if base is None or base.category != unit.category or not base.factor_to_base:
                    continue
                value = number * Decimal(str(unit.factor_to_base)) / Decimal(str(base.factor_to_base))
            found.append(_value_exists(AttributeValue.attribute_id == attr["id"], AttributeValue.value_num == round_half_up(value)))
        return found

    def _option_matches(self, word: str, attributes: list[dict]) -> list:
        """Lựa chọn có một từ bắt đầu bằng chữ gõ; chữ gõ là số thì phải bằng trọn nhãn (`28` không ra `280`)."""
        folded, lowered = fold(word), word.lower()
        accented = folded != lowered
        number = _to_number(folded) if re.fullmatch(_NUMBER, folded) else None
        ids = []
        for attr in attributes:
            if attr["data_type"] != AttributeDataType.CHOICE:
                continue
            for option in attr["options"]:
                label = option["label"].lower()
                if number is not None:
                    hit = re.fullmatch(_NUMBER, label.strip()) is not None and _to_number(label.strip()) == number
                else:
                    hit = any(w.startswith(lowered if accented else folded) for w in re.split(r"[^\w]+", label if accented else fold(label)))
                if hit:
                    ids.append((attr["id"], option["id"]))
        if not ids:
            return []
        return [_value_exists(AttributeValue.attribute_id.in_({a for a, _ in ids}), AttributeValue.value_option_id.in_([o for _, o in ids]))]

    def _attribute_matches(self, word: str, attributes: list[dict]) -> list:
        folded = fold(word)
        size, measure = _SIZE.match(folded), _MEASURE.match(folded)
        if size:
            unit = self._unit(size.group(2))
            lengths = [a for a in attributes if a["unit_id"] and self._is_length(a)]
            numbers = [_to_number(n) for n in re.split(r"[x*]", size.group(1))]
            parts = [or_(*m) for n in numbers if n is not None and (m := self._number_matches(n, unit, lengths))]
            return [and_(*parts)] if parts and len(parts) == len(numbers) else []
        if measure and (measure.group(2) is None or self._unit(measure.group(2))):
            number = _to_number(measure.group(1))
            if number is None:
                return []
            found = self._number_matches(number, self._unit(measure.group(2)), attributes)
            return found + (self._option_matches(measure.group(1), attributes) if measure.group(2) is None else [])
        return self._option_matches(word, attributes)

    def _is_length(self, attr: dict) -> bool:
        base, meter = self.units_by_id.get(attr["unit_id"]), self.units_by_name.get("mm")
        return base is not None and meter is not None and base.category == meter.category

    def _named_attributes(self, words: list[str]) -> list[dict]:
        """Thuộc tính có tên bắt đầu bằng các chữ này: `cổ` và `cổ chai` đều là *Cổ chai*. Gõ có dấu thì so có dấu."""
        typed = " ".join(words).lower()
        plain = fold(typed) == typed
        return [a for a in self.attributes if f"{fold(a['name']) if plain else a['name'].lower()} ".startswith(f"{typed} ")]

    def _group_matches(self, word: str) -> list:
        hits = [g for g in self.groups if fold(word) in fold(g.name).split()]
        if not hits:
            return []
        return [or_(Product.item_group_id.in_([g.id for g in hits]),
                    and_(Product.item_group_id.is_(None), Product.item_group.in_([g.name for g in hits])))]

    def _join_unit(self, words: list[str], at: int) -> tuple[str, int]:
        """`500 ml` gõ rời thành một chữ `500ml`; trả chữ và số từ đã dùng."""
        if at + 1 < len(words) and re.fullmatch(_NUMBER, fold(words[at])) and self._unit(fold(words[at + 1])):
            return words[at] + words[at + 1], 2
        return words[at], 1

    def parse(self, keyword: str) -> list[KeywordTerm]:
        words = keyword.split()[:SEARCH_MAX_WORDS * 2]
        terms: list[KeywordTerm] = []
        at = 0
        while at < len(words):
            term, used = self._parse_named(words, at) or self._parse_plain(words, at)
            terms.append(term)
            at += used
        return terms

    def _parse_named(self, words: list[str], at: int) -> tuple[KeywordTerm, int] | None:
        for size in (3, 2, 1):
            named = self._named_attributes(words[at:at + size]) if at + size <= len(words) else []
            if not named:
                continue
            flags = [a["id"] for a in named if a["data_type"] == AttributeDataType.BOOLEAN and len(a["name"].split()) == size]
            if flags:
                label = " ".join(words[at:at + size])
                yes = _value_exists(AttributeValue.attribute_id.in_(flags), AttributeValue.value_num == 1)
                return KeywordTerm(label, [yes], [build_search_condition(label)]), size
            if at + size >= len(words):
                continue
            value, used = self._join_unit(words, at + size)
            matches = self._attribute_matches(value, named)
            if matches:
                #  Tên mã thường ghi liền *cổ 28* mà chưa khai thuộc tính, nên cụm chữ đứng cạnh nhau cũng tính là khớp.
                phrase = fold(" ".join(words[at:at + size + used]))
                return KeywordTerm(" ".join(words[at:at + size + used]), matches, [Product.search_text.contains(phrase, autoescape=True)]), size + used
        return None

    def _parse_plain(self, words: list[str], at: int) -> tuple[KeywordTerm, int]:
        word, used = self._join_unit(words, at)
        text = [build_search_condition(word)]
        if used == 2:
            text.append(Product.search_text.contains(fold(f"{words[at]} {words[at + 1]}"), autoescape=True))
        return KeywordTerm(word, self._attribute_matches(word, self.attributes), text + self._group_matches(word)), used


def build_match_condition(terms: list[KeywordTerm]):
    return and_(*(or_(*t.attribute, *t.text) for t in terms))


def build_match_score(terms: list[KeywordTerm]):
    """Điểm xếp: khớp thuộc tính đã khai 2, tên có đúng chữ gõ (kể cả dấu) 1, chỉ trùng chữ bỏ dấu 0 (`đỏ` nằm trong *đông*)."""
    score = literal(0)
    for term in terms:
        branches = [(or_(*term.attribute), 2)] if term.attribute else []
        score = score + case(*branches, (Product.name.contains(term.label, autoescape=True), 1), else_=0)
    return score
