-- Chay thu co so du lieu phan San pham ban 1.1 tren database rieng sp_thu (MySQL cua stack local).
-- CANH BAO: dong dau XOA database sp_thu roi dung lai. Chi chay o may local. Migration that phai sinh bang Alembic.
-- Tep nay chi co ASCII. Du lieu tieng Viet nap bang Python (utf8mb4).
DROP DATABASE IF EXISTS sp_thu;
CREATE DATABASE sp_thu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sp_thu;

-- 1. Chep sau bang dang co tu database dev local (cau truc + du lieu)
CREATE TABLE tab_product LIKE `dego-erp`.tab_product;       INSERT INTO tab_product SELECT * FROM `dego-erp`.tab_product;
CREATE TABLE tab_unit LIKE `dego-erp`.tab_unit;             INSERT INTO tab_unit SELECT * FROM `dego-erp`.tab_unit;
CREATE TABLE tab_item_group LIKE `dego-erp`.tab_item_group; INSERT INTO tab_item_group SELECT * FROM `dego-erp`.tab_item_group;
CREATE TABLE tab_supplier LIKE `dego-erp`.tab_supplier;     INSERT INTO tab_supplier SELECT * FROM `dego-erp`.tab_supplier;
CREATE TABLE tab_company LIKE `dego-erp`.tab_company;       INSERT INTO tab_company SELECT * FROM `dego-erp`.tab_company;
CREATE TABLE tab_brand LIKE `dego-erp`.tab_brand;           INSERT INTO tab_brand SELECT * FROM `dego-erp`.tab_brand;

-- 2. Ba bang dang co: them cot (muc 4.1, 4.2, 4.7)
ALTER TABLE tab_product
  MODIFY item_group VARCHAR(100) NOT NULL,
  MODIFY unit VARCHAR(100) NOT NULL,
  ADD item_role SMALLINT NOT NULL DEFAULT 0,
  ADD item_group_id BIGINT NULL,
  ADD stock_unit_id BIGINT NULL,
  ADD brand_id BIGINT NULL,
  ADD legal_name_id BIGINT NULL,
  ADD trade_name VARCHAR(255) NOT NULL DEFAULT '',
  ADD tax_code VARCHAR(50) NOT NULL DEFAULT '',
  ADD biz_status SMALLINT NOT NULL DEFAULT 1,
  ADD design_status SMALLINT NOT NULL DEFAULT 0,
  ADD legal_status SMALLINT NOT NULL DEFAULT 0,
  ADD is_stock_item TINYINT(1) NOT NULL DEFAULT 1,
  ADD track_lot TINYINT(1) NOT NULL DEFAULT 0,
  ADD shelf_life_days INT NULL,
  ADD design_note VARCHAR(500) NOT NULL DEFAULT '',
  ADD search_text VARCHAR(1200) NOT NULL DEFAULT '';

ALTER TABLE tab_unit
  ADD category SMALLINT NOT NULL DEFAULT 0,
  ADD symbol VARCHAR(25) NOT NULL DEFAULT '',
  ADD factor_to_base DECIMAL(24,10) NULL,
  ADD is_base TINYINT(1) NOT NULL DEFAULT 0,
  ADD must_be_whole TINYINT(1) NOT NULL DEFAULT 0,
  ADD KEY ix_unit_category (category, is_base);

ALTER TABLE tab_supplier
  ADD is_processor TINYINT(1) NOT NULL DEFAULT 0,
  ADD is_internal TINYINT(1) NOT NULL DEFAULT 0;

-- 3. Muoi ba bang moi
CREATE TABLE tab_product_brand (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(25) NOT NULL,
  name VARCHAR(100) NOT NULL DEFAULT '',
  order_dept_code VARCHAR(25) NOT NULL DEFAULT '',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_product_brand_code (code)
) ENGINE=InnoDB;

CREATE TABLE tab_legal_name (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(50) NOT NULL,
  name VARCHAR(255) NOT NULL,
  category SMALLINT NOT NULL DEFAULT 9,
  active_ingredient VARCHAR(500) NOT NULL DEFAULT '',
  search_text VARCHAR(800) NOT NULL DEFAULT '',
  note VARCHAR(500) NOT NULL DEFAULT '',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_legal_name_code (code),
  UNIQUE KEY uq_legal_name_name (name),
  KEY ix_legal_name_category (category)
) ENGINE=InnoDB;

ALTER TABLE tab_product
  ADD CONSTRAINT fk_product_item_group FOREIGN KEY (item_group_id) REFERENCES tab_item_group (id) ON DELETE RESTRICT,
  ADD CONSTRAINT fk_product_stock_unit FOREIGN KEY (stock_unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT,
  ADD CONSTRAINT fk_product_brand FOREIGN KEY (brand_id) REFERENCES tab_product_brand (id) ON DELETE RESTRICT,
  ADD CONSTRAINT fk_product_legal_name FOREIGN KEY (legal_name_id) REFERENCES tab_legal_name (id) ON DELETE RESTRICT,
  ADD KEY ix_product_role (item_role, is_active, code),
  ADD KEY ix_product_group (item_group_id, is_active, code),
  ADD KEY ix_product_brand (brand_id, item_role),
  ADD KEY ix_product_legal (legal_name_id),
  ADD KEY ix_product_status (biz_status, design_status);

CREATE TABLE tab_bom (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(50) NOT NULL,
  product_id BIGINT NOT NULL,
  product_code VARCHAR(50) NOT NULL DEFAULT '',
  version_no INT NOT NULL DEFAULT 1,
  replaces_bom_id BIGINT NULL,
  status SMALLINT NOT NULL DEFAULT 1,
  is_default TINYINT(1) NOT NULL DEFAULT 0,
  processor_id BIGINT NULL,
  carton_qty INT NOT NULL DEFAULT 0,
  box_qty INT NOT NULL DEFAULT 0,
  base_qty DECIMAL(18,4) NOT NULL DEFAULT 1,
  base_unit_id BIGINT NOT NULL,
  density DECIMAL(10,4) NULL,
  purpose SMALLINT NOT NULL DEFAULT 1,
  company_id BIGINT NULL,
  valid_from DATE NULL,
  valid_to DATE NULL,
  note VARCHAR(500) NOT NULL DEFAULT '',
  import_batch_id BIGINT NOT NULL DEFAULT 0,
  default_slot BIGINT GENERATED ALWAYS AS (CASE WHEN status = 3 AND is_default = 1 THEN product_id END) VIRTUAL,
  processor_key BIGINT GENERATED ALWAYS AS (COALESCE(processor_id, 0)) VIRTUAL,
  company_key BIGINT GENERATED ALWAYS AS (COALESCE(company_id, 0)) VIRTUAL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_bom_code (code),
  UNIQUE KEY uq_bom_product_version (product_id, version_no),
  UNIQUE KEY uq_bom_replaces (replaces_bom_id),
  UNIQUE KEY uq_bom_default (default_slot, processor_key, purpose, company_key),
  KEY ix_bom_processor (processor_id, status),
  KEY ix_bom_updated (updated_at),
  CONSTRAINT fk_bom_product FOREIGN KEY (product_id) REFERENCES tab_product (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_replaces FOREIGN KEY (replaces_bom_id) REFERENCES tab_bom (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_processor FOREIGN KEY (processor_id) REFERENCES tab_supplier (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_base_unit FOREIGN KEY (base_unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_company FOREIGN KEY (company_id) REFERENCES tab_company (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_bom_line (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  bom_id BIGINT NOT NULL,
  line_no SMALLINT NOT NULL DEFAULT 0,
  line_role SMALLINT NOT NULL,
  component_id BIGINT NULL,
  component_code VARCHAR(50) NOT NULL DEFAULT '',
  component_text VARCHAR(255) NOT NULL DEFAULT '',
  component_bom_id BIGINT NULL,
  qty DECIMAL(18,6) NULL,
  qty_basis SMALLINT NOT NULL DEFAULT 1,
  unit_id BIGINT NULL,
  density DECIMAL(10,4) NULL,
  loss_pct DECIMAL(5,2) NULL,
  supplied_by SMALLINT NOT NULL DEFAULT 0,
  same_as_product_id BIGINT NULL,
  note VARCHAR(255) NOT NULL DEFAULT '',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  KEY ix_bom_line_bom (bom_id, line_no),
  KEY ix_bom_line_component (component_id, line_role, bom_id),
  KEY ix_bom_line_pin (component_bom_id),
  KEY ix_bom_line_same (same_as_product_id),
  CONSTRAINT fk_bom_line_bom FOREIGN KEY (bom_id) REFERENCES tab_bom (id) ON DELETE CASCADE,
  CONSTRAINT fk_bom_line_component FOREIGN KEY (component_id) REFERENCES tab_product (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_line_pin FOREIGN KEY (component_bom_id) REFERENCES tab_bom (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_line_unit FOREIGN KEY (unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT,
  CONSTRAINT fk_bom_line_same FOREIGN KEY (same_as_product_id) REFERENCES tab_product (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_attribute (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(50) NOT NULL,
  name VARCHAR(100) NOT NULL,
  name_key VARCHAR(100) NOT NULL,
  data_type SMALLINT NOT NULL,
  unit_id BIGINT NULL,
  is_system TINYINT(1) NOT NULL DEFAULT 0,
  sort_order INT NOT NULL DEFAULT 0,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_attribute_code (code),
  UNIQUE KEY uq_attribute_name_key (name_key),
  CONSTRAINT fk_attribute_unit FOREIGN KEY (unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_attribute_option (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  attribute_id BIGINT NOT NULL,
  code VARCHAR(50) NOT NULL,
  label VARCHAR(100) NOT NULL,
  label_key VARCHAR(100) NOT NULL,
  sort_order INT NOT NULL DEFAULT 0,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_attr_option_code (attribute_id, code),
  UNIQUE KEY uq_attr_option_label (attribute_id, label_key),
  CONSTRAINT fk_attr_option_attribute FOREIGN KEY (attribute_id) REFERENCES tab_attribute (id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE tab_attribute_value (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  source_type SMALLINT NOT NULL DEFAULT 1,
  source_id BIGINT NOT NULL,
  attribute_id BIGINT NOT NULL,
  value_text VARCHAR(500) NOT NULL DEFAULT '',
  value_num DECIMAL(18,4) NULL,
  value_unit_id BIGINT NULL,
  value_option_id BIGINT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_attr_value (source_type, source_id, attribute_id, value_option_id),
  KEY ix_attr_value_option (attribute_id, value_option_id, source_type, source_id),
  KEY ix_attr_value_num (attribute_id, value_num, source_type, source_id),
  CONSTRAINT fk_attr_value_attribute FOREIGN KEY (attribute_id) REFERENCES tab_attribute (id) ON DELETE RESTRICT,
  CONSTRAINT fk_attr_value_unit FOREIGN KEY (value_unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_item_group_attribute (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  item_group_id BIGINT NOT NULL,
  attribute_id BIGINT NOT NULL,
  sort_order INT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_group_attribute (item_group_id, attribute_id),
  CONSTRAINT fk_group_attr_group FOREIGN KEY (item_group_id) REFERENCES tab_item_group (id) ON DELETE CASCADE,
  CONSTRAINT fk_group_attr_attribute FOREIGN KEY (attribute_id) REFERENCES tab_attribute (id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE tab_product_supplier_code (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  product_id BIGINT NOT NULL,
  supplier_id BIGINT NOT NULL,
  supplier_item_code VARCHAR(100) NOT NULL DEFAULT '',
  supplier_item_name VARCHAR(255) NOT NULL DEFAULT '',
  supplier_unit_id BIGINT NULL,
  conversion_factor DECIMAL(18,6) NOT NULL DEFAULT 1,
  stock_condition SMALLINT NOT NULL DEFAULT 1,
  is_default TINYINT(1) NOT NULL DEFAULT 0,
  status SMALLINT NOT NULL DEFAULT 1,
  approved_at DATETIME NULL,
  approved_by BIGINT NULL,
  note VARCHAR(500) NOT NULL DEFAULT '',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_supplier_code (supplier_id, supplier_item_code, product_id, stock_condition),
  KEY ix_supplier_code_product (product_id, supplier_id),
  KEY ix_supplier_code_status (status),
  CONSTRAINT fk_supplier_code_product FOREIGN KEY (product_id) REFERENCES tab_product (id) ON DELETE RESTRICT,
  CONSTRAINT fk_supplier_code_supplier FOREIGN KEY (supplier_id) REFERENCES tab_supplier (id) ON DELETE RESTRICT,
  CONSTRAINT fk_supplier_code_unit FOREIGN KEY (supplier_unit_id) REFERENCES tab_unit (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_legal_record (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  legal_name_id BIGINT NOT NULL,
  record_no INT NOT NULL DEFAULT 1,
  biz_status SMALLINT NOT NULL DEFAULT 1,
  ownership_type SMALLINT NOT NULL DEFAULT 0,
  supply_mode SMALLINT NOT NULL DEFAULT 0,
  invoice_in_company_id BIGINT NULL,
  document_url VARCHAR(500) NOT NULL DEFAULT '',
  source_ref VARCHAR(100) NULL,
  note VARCHAR(500) NOT NULL DEFAULT '',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  KEY ix_legal_record_name (legal_name_id, record_no),
  UNIQUE KEY uq_legal_record_source (source_ref),
  KEY ix_legal_record_biz (biz_status),
  CONSTRAINT fk_legal_record_name FOREIGN KEY (legal_name_id) REFERENCES tab_legal_name (id) ON DELETE CASCADE,
  CONSTRAINT fk_legal_record_company FOREIGN KEY (invoice_in_company_id) REFERENCES tab_company (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_legal_record_party (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  legal_record_id BIGINT NOT NULL,
  party_role SMALLINT NOT NULL,
  party_name VARCHAR(255) NOT NULL DEFAULT '',
  company_id BIGINT NULL,
  supplier_id BIGINT NULL,
  note VARCHAR(255) NOT NULL DEFAULT '',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  KEY ix_legal_party_record (legal_record_id, party_role),
  KEY ix_legal_party_company (company_id),
  KEY ix_legal_party_supplier (supplier_id),
  CONSTRAINT fk_legal_party_record FOREIGN KEY (legal_record_id) REFERENCES tab_legal_record (id) ON DELETE CASCADE,
  CONSTRAINT fk_legal_party_company FOREIGN KEY (company_id) REFERENCES tab_company (id) ON DELETE RESTRICT,
  CONSTRAINT fk_legal_party_supplier FOREIGN KEY (supplier_id) REFERENCES tab_supplier (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_legal_document (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  legal_record_id BIGINT NOT NULL,
  doc_type SMALLINT NOT NULL,
  doc_no VARCHAR(100) NOT NULL DEFAULT '',
  issued_date DATE NULL,
  valid_from DATE NULL,
  valid_to DATE NULL,
  is_perpetual TINYINT(1) NOT NULL DEFAULT 0,
  is_renewing TINYINT(1) NOT NULL DEFAULT 0,
  renewal_note VARCHAR(255) NOT NULL DEFAULT '',
  supplier_id BIGINT NULL,
  note VARCHAR(500) NOT NULL DEFAULT '',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  KEY ix_legal_doc_record (legal_record_id, doc_type),
  KEY ix_legal_doc_valid_to (valid_to),
  CONSTRAINT fk_legal_doc_record FOREIGN KEY (legal_record_id) REFERENCES tab_legal_record (id) ON DELETE CASCADE,
  CONSTRAINT fk_legal_doc_supplier FOREIGN KEY (supplier_id) REFERENCES tab_supplier (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE tab_legal_record_scope (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  legal_record_id BIGINT NOT NULL,
  brand_id BIGINT NULL,
  company_id BIGINT NULL,
  supplier_id BIGINT NULL,
  product_id BIGINT NULL,
  relation_type SMALLINT NOT NULL DEFAULT 0,
  note VARCHAR(255) NOT NULL DEFAULT '',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by BIGINT NOT NULL DEFAULT 0,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_by BIGINT NOT NULL DEFAULT 0,
  KEY ix_legal_scope_record (legal_record_id),
  KEY ix_legal_scope_brand (brand_id),
  KEY ix_legal_scope_company (company_id),
  KEY ix_legal_scope_supplier (supplier_id),
  KEY ix_legal_scope_product (product_id),
  CONSTRAINT fk_legal_scope_record FOREIGN KEY (legal_record_id) REFERENCES tab_legal_record (id) ON DELETE CASCADE,
  CONSTRAINT fk_legal_scope_brand FOREIGN KEY (brand_id) REFERENCES tab_product_brand (id) ON DELETE RESTRICT,
  CONSTRAINT fk_legal_scope_company FOREIGN KEY (company_id) REFERENCES tab_company (id) ON DELETE RESTRICT,
  CONSTRAINT fk_legal_scope_supplier FOREIGN KEY (supplier_id) REFERENCES tab_supplier (id) ON DELETE RESTRICT,
  CONSTRAINT fk_legal_scope_product FOREIGN KEY (product_id) REFERENCES tab_product (id) ON DELETE RESTRICT,
  CONSTRAINT ck_legal_scope_one CHECK (
    (brand_id IS NOT NULL) + (company_id IS NOT NULL) + (supplier_id IS NOT NULL) + (product_id IS NOT NULL) = 1)
) ENGINE=InnoDB;

SELECT COUNT(*) AS so_bang FROM information_schema.tables WHERE table_schema = 'sp_thu';
