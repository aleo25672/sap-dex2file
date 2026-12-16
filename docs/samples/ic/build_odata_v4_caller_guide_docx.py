#!/usr/bin/env python3
"""Build docs/ODATA_V4_CALLER_GUIDE.docx.

Caller reference guide for external applications consuming the ZEVO OData V4
Web API services. Run from the repository root:

    python3 docs/samples/ic/build_odata_v4_caller_guide_docx.py
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parents[1]
OUT = DOCS / "ODATA_V4_CALLER_GUIDE.docx"

NAVY = "1F4E79"
ALT = "F3F6F9"
CODE_BG = "F4F6F8"
WHITE = RGBColor(255, 255, 255)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
NAVY_RGB = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x55, 0x55, 0x55)
META = RGBColor(0x33, 0x33, 0x33)


def set_run_font(run, size=11, bold=False, color=None, name="Calibri"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_para(doc, text, size=11, bold=False, space_after=8, space_before=0):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.line_spacing = 1.08
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, color=BLACK)
    return paragraph


def add_code(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    cell = table.rows[0].cells[0]
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.05
    run = paragraph.add_run(text)
    set_run_font(run, size=8.5, color=BLACK, name="Consolas")
    shade_cell(cell, CODE_BG)
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), "90")
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)
    prevent_row_split(table.rows[0])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def shade_cell(cell, fill: str):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, size=8.5, bold=False, color=None, fill=None):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(1)
    paragraph.paragraph_format.space_after = Pt(1)
    run = paragraph.add_run("" if text is None else str(text))
    set_run_font(run, size=size, bold=bold, color=color or BLACK)
    if fill:
        shade_cell(cell, fill)
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), "60")
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def prevent_row_split(row):
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def repeat_header(row):
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def add_table(doc, headers, rows, font=8.5):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for index, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[index], header, size=font, bold=True, color=WHITE, fill=NAVY)
    repeat_header(table.rows[0])
    prevent_row_split(table.rows[0])
    for r_index, row in enumerate(rows):
        fill = ALT if r_index % 2 else "FFFFFF"
        for c_index, value in enumerate(row):
            set_cell_text(table.rows[r_index + 1].cells[c_index], value, size=font, fill=fill)
        prevent_row_split(table.rows[r_index + 1])
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table


def add_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("ZEVO OData V4 Caller Reference Guide  ·  ")
    set_run_font(run, size=8, color=GRAY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    page_run = paragraph.add_run()
    set_run_font(page_run, size=8, color=GRAY)
    page_run._r.append(fld_begin)
    page_run._r.append(instr)
    page_run._r.append(fld_end)


def bullet(doc, text):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(text)
    set_run_font(run, size=11, color=BLACK)


def numbered(doc, steps):
    for index, step in enumerate(steps, start=1):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.paragraph_format.left_indent = Cm(0.75)
        run = paragraph.add_run(f"{index}. {step}")
        set_run_font(run, size=11, color=BLACK)


def main() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.orientation = 0
    add_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = BLACK
    for style_name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style.font.color.rgb = NAVY_RGB
        style.font.size = Pt(size)
        style.font.bold = True

    core = doc.core_properties
    core.title = "ZEVO OData V4 Caller Reference Guide"
    core.subject = "Requirements and conventions for applications calling ZEVO OData V4 services"
    core.category = "OData V4"

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(2)
    run = title.add_run("ZEVO OData V4 Caller Reference Guide")
    set_run_font(run, size=22, bold=True, color=NAVY_RGB)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(2)
    run = subtitle.add_run("What a calling application must do when using the ZEVO OData V4 Web APIs")
    set_run_font(run, size=13, color=NAVY_RGB)

    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(12)
    run = meta.add_run(
        "Release: SAP S/4HANA 2023 FPS02 (02 (10/2024) FPS), S4CORE 108 line, branch compat/s4-2023-fps02\n"
        "Services: ZEVO_C2P · ZEVO_C2C · ZEVO_GENERALLEDGER · ZEVO_MD · ZEVO_ORG (OData V4), C_TRIALBALANCE_CDS (OData V2, SAP standard)\n"
        "Repository: aleo25672/sap-dex2file"
    )
    set_run_font(run, size=10, color=META)

    # 1. Purpose
    doc.add_heading("1. Purpose and scope", level=1)
    add_para(
        doc,
        "This guide defines the contract for any external application, ETL pipeline, or integration "
        "calling the ZEVO OData V4 services on SAP S/4HANA 2023 FPS02. The five ZEVO services are read-only, "
        "typed OData V4 Web APIs built on classic CDS views with explicit field lists and one-way "
        "associations. The trial balance is read from SAP's standard V2 service C_TRIALBALANCE_CDS (section 8.6).",
    )
    add_para(
        doc,
        "A calling application must handle six responsibilities on its own: authentication and "
        "transport, metadata discovery, query filtering (especially on high-volume entities), "
        "pagination, incremental delta watermarks, and client-side joins across service bindings.",
    )

    # 2. Business description
    doc.add_heading("2. What the services provide", level=1)
    add_para(
        doc,
        "The five services are a read-only view of what is already posted in S/4HANA. "
        "A calling application uses them to read purchasing, sales, the accounting journal, "
        "business partners and products, and the company structure. It does not create or "
        "change documents in SAP.",
    )
    add_para(doc, "Purchasing — ZEVO_C2P", bold=True, space_after=4)
    add_para(
        doc,
        "The buy side of the company. Requisitions, purchasing contracts, purchase orders, "
        "goods receipts, and supplier invoices, with the supplier named on each document. "
        "From this service an application can follow what was ordered, what arrived, and "
        "what the supplier billed.",
    )
    add_para(doc, "Sales — ZEVO_C2C", bold=True, space_after=4)
    add_para(
        doc,
        "The sell side of the company. Sales contracts, sales-order items, outbound deliveries, "
        "customer billing, and goods issues, with the customer named on each document. "
        "From this service an application can follow what was sold, what was shipped, and "
        "what the customer was billed.",
    )
    add_para(doc, "Accounting journal — ZEVO_GENERALLEDGER", bold=True, space_after=4)
    add_para(
        doc,
        "The general ledger. Each posted line carries the company, the account, the amount, "
        "the dates, the source ledger, and the business document that created the posting. "
        "An application uses it to match purchases and sales to the books, to follow open "
        "items through to payment, and to read the ledger for a company and a period. "
        "Lines on an extension ledger are read through the source-ledger master, not the "
        "leading-ledger master.",
    )
    add_para(doc, "Partners and products — ZEVO_MD", bold=True, space_after=4)
    add_para(
        doc,
        "Who the company trades with, and what it buys and sells. The full business partner, "
        "the supplier and customer records, bank details, and the product. Purchasing and sales "
        "documents carry the partner number and a short name. This service is where the "
        "application reads the complete partner, the bank account, and the product master.",
    )
    add_para(doc, "Company structure — ZEVO_ORG", bold=True, space_after=4)
    add_para(
        doc,
        "How the company is organized. Company codes, plants, storage locations, cost centers, "
        "profit centers, and the purchasing and sales organizations, including which plant "
        "belongs to which company and which sales area covers which plant.",
    )
    add_para(
        doc,
        "A complete reading of one business event uses more than one service. The operational "
        "document comes from purchasing or sales, the partner and product from master data, "
        "the plant and company from the organization service, and the financial effect from "
        "the general ledger. The application joins those results itself. Section 9 lists the keys. "
        "The trial balance is a separate standard service, described in section 8.6.",
    )

    # 3. Service catalog
    doc.add_heading("3. Service catalog and base URLs", level=1)
    add_para(
        doc,
        "Every ZEVO OData V4 service follows the same SAP Gateway Web API URL pattern (the trial-balance service in the last row uses the V2 pattern shown in section 8.6). Replace "
        "{host}:{port} with your S/4HANA HTTPS endpoint (for example, 10.0.0.19:44300 on the CAL landscape).",
    )
    add_code(
        doc,
        "https://{host}:{port}/sap/opu/odata4/sap/{service}/srvd_a2x/sap/{service}/0001/",
    )
    add_table(
        doc,
        ["Service", "Base path", "Owns", "Typical caller use"],
        [
            [
                "ZEVO_C2P",
                "/sap/opu/odata4/sap/zevo_c2p/srvd_a2x/sap/zevo_c2p/0001/",
                "P2P documents (PR, contract, PO, GR, supplier invoice) + lean BP",
                "Procure-to-pay extraction and document-flow correlation",
            ],
            [
                "ZEVO_C2C",
                "/sap/opu/odata4/sap/zevo_c2c/srvd_a2x/sap/zevo_c2c/0001/",
                "OTC documents (sales contract, SO item/schedule, delivery, billing, GI) + lean BP",
                "Order-to-cash extraction and shipment/billing correlation",
            ],
            [
                "ZEVO_GENERALLEDGER",
                "/sap/opu/odata4/sap/zevo_generalledger/srvd_a2x/sap/zevo_generalledger/0001/",
                "G/L journal line items (ACDOCA) + FI org masters",
                "Accounting reconciliation, clearing lookup, anomaly detection",
            ],
            [
                "ZEVO_MD",
                "/sap/opu/odata4/sap/zevo_md/srvd_a2x/sap/zevo_md/0001/",
                "Full BusinessPartner, DEX supplier/customer roles, rich Supplier/Customer, Bank, Product",
                "Canonical partner, bank, plant/trading-partner, and product lookup",
            ],
            [
                "ZEVO_ORG",
                "/sap/opu/odata4/sap/zevo_org/srvd_a2x/sap/zevo_org/0001/",
                "Enterprise structure nodes, assignment edges, language-dependent texts",
                "Org hierarchy, Plant → CompanyCode mapping, sales/purchasing orgs",
            ],
            [
                "C_TRIALBALANCE_CDS (SAP standard, OData V2)",
                "/sap/opu/odata/sap/C_TRIALBALANCE_CDS/",
                "Trial balance by G/L account: starting, debit, credit, and ending balances",
                "Balance reporting and reconciliation (section 8.6)",
            ],
        ],
    )
    add_para(
        doc,
        "Always read {base}/$metadata at onboarding or after a system upgrade to verify the exact "
        "entity sets, property names, key fields, and navigations exposed on the target system.",
    )

    # 3. HTTP, Auth, Headers
    doc.add_heading("4. HTTP, authentication, and headers", level=1)
    add_table(
        doc,
        ["Requirement", "What the caller must do"],
        [
            ["Transport", "Use HTTPS over VPN or approved network path to the SAP Gateway port (typically 44300)."],
            ["HTTP method", "Use GET only. All ZEVO OData V4 services are read-only; no POST/PATCH/DELETE and no CSRF token fetch is required."],
            ["Authentication", "Send SAP credentials on every request (HTTP Basic Auth or OAuth 2.0 / Principal Propagation as configured in your landscape)."],
            ["SAP client", "Pass sap-client={NNN} as a query parameter (or via default ICF client) when the system has multiple clients."],
            ["Response format", "Send Accept: application/json (OData V4 defaults to JSON, but setting the header explicitly avoids XML surprises)."],
            ["URL encoding", "Percent-encode spaces (%20) and special characters in $filter values. Keep single quotes around string literals."],
            ["SAP leading zeros", "Preserve leading zeros on SAP IDs in $filter literals (e.g. '0001000559', '0011002000', '0000006321', '0090005785')."],
        ],
    )

    # 4. Query options
    doc.add_heading("5. OData V4 query options", level=1)
    add_table(
        doc,
        ["Option", "Rule / Syntax", "Example"],
        [
            ["$filter", "Strings in single quotes; dates as YYYY-MM-DD (no quotes); timestamps as YYYY-MM-DDTHH:MM:SSZ. Operators: eq, ne, gt, ge, lt, le, and, or.", "$filter=CompanyCode eq '1710' and PostingDate ge 2026-12-01"],
            ["$select", "Request only the columns your application needs to reduce payload size and database work.", "$select=CompanyCode,AccountingDocument,GLAccount,AmountInCompanyCodeCurrency"],
            ["$expand", "SADL keeps the CDS leading underscore. Use _GLAccount, not GLAccount. Nested and filtered expands are supported.", "$expand=_GLAccount,_CompanyCode,_Ledger"],
            ["$orderby", "Specify a deterministic sort order whenever paging with $skip/$top or running incremental delta loads.", "$orderby=LastChangeDateTime asc"],
            ["$top / $skip", "Bound every collection request with $top (e.g. 500 or 1000). Use $skip or @odata.nextLink for subsequent pages.", "$top=1000&$skip=0"],
            ["$count=true", "Returns @odata.count in the JSON envelope so the caller knows total matching rows.", "$count=true&$top=1000"],
        ],
    )
    add_para(
        doc,
        "Batching multiple IDs: do not assume the OData V4 'in' operator is enabled on every S/4HANA "
        "stack. Use modest 'or' chains (20–50 keys per request) such as PurchaseOrder eq '4500002146' "
        "or PurchaseOrder eq '4500002147'.",
    )

    # 5. Pagination and volume control
    doc.add_heading("6. Pagination and mandatory volume filters", level=1)
    add_para(
        doc,
        "Never issue an unbounded GET against a transactional entity set. The caller must enforce "
        "page sizes and mandatory scope filters:",
    )
    numbered(
        doc,
        [
            "Always pass $top (recommended 500–1000 rows per page). Check the JSON response for @odata.nextLink; if present, follow it verbatim until it is absent.",
            "If driving pagination manually with $skip and $top, always include a deterministic $orderby on the entity key or LastChangeDateTime so rows do not shift between pages.",
            "On ZEVO_GENERALLEDGER / GLAccountLineItem, always filter by CompanyCode, FiscalYear, SourceLedger (e.g. '0L'), and a date range (PostingDate or LastChangeDateTime).",
            "For trial balances, call the standard V2 service C_TRIALBALANCE_CDS (section 8.6). It is not part of ZEVO_GENERALLEDGER.",
            "On ZEVO_C2P / GoodsMovementDocument and ZEVO_C2C / GoodsMovementDocument, the underlying CDS view has NO WHERE clause. Callers must supply a scenario filter: PurchaseOrder ne '' for C2P, or DeliveryDocument ne '' / SalesOrder ne '' / GoodsMovementType eq '601' for C2C.",
            "On ZEVO_C2C / SalesDocumentItem and SalesDocumentScheduleLine, filter SDDocumentCategory eq 'C' to restrict results to sales orders.",
            "On ZEVO_C2P / PurchaseOrderHistory, filter PurchasingHistoryDocumentType ('1' = goods receipt, '2' = invoice receipt) before expanding _GoodsMovement or _SupplierInvoice.",
        ],
    )
    add_code(
        doc,
        "GET https://{host}:{port}/sap/opu/odata4/sap/zevo_generalledger/srvd_a2x/sap/zevo_generalledger/0001/GLAccountLineItem\n"
        "  ?$filter=CompanyCode eq '1710' and FiscalYear eq '2026' and SourceLedger eq '0L' and PostingDate ge 2026-12-01\n"
        "  &$orderby=AccountingDocument asc,LedgerGLLineItem asc\n"
        "  &$count=true&$top=1000",
    )

    # 6. Delta / incremental extraction
    doc.add_heading("7. Incremental (delta) extraction", level=1)
    add_para(
        doc,
        "The OData V4 services are stateless; delta tracking is caller-managed. Use the annotated "
        "change timestamp on each entity set:",
    )
    add_table(
        doc,
        ["Entity group", "Preferred delta field", "Notes"],
        [
            ["GLAccountLineItem, PO, PO Item, Contract, Contract Item, PR Item, SO Item", "LastChangeDateTime", "UTC timestamp; filter with gt or ge and $orderby=LastChangeDateTime asc."],
            ["BusinessPartner (lean and MD)", "LastChangeDate / LastChangeTime", "Date-based watermark; filter LastChangeDate ge YYYY-MM-DD."],
            ["BusinessPartnerBank", "BPBankDetailsChangeDate", "Date-based watermark."],
            ["GoodsMovementDocument / PurchaseOrderHistory", "PostingDate / AccountingDocumentCreationDate", "Append-only operational documents; filter on PostingDate or CreationDate."],
        ],
    )
    numbered(
        doc,
        [
            "Store the maximum LastChangeDateTime returned by the previous successful run as your watermark.",
            "On the next run, query with LastChangeDateTime ge {watermark} (or subtract a small overlap window such as 5 minutes to guard against in-flight commits).",
            "Upsert / deduplicate rows in your target store using the entity's OData key fields (for example, SourceLedger + CompanyCode + FiscalYear + AccountingDocument + LedgerGLLineItem for GL).",
            "Advance the saved watermark only after all pages of the run have been committed to the target store.",
        ],
    )

    # 7. Service-by-service reference
    doc.add_heading("8. Service-by-service entity and navigation reference", level=1)

    doc.add_heading("8.1 ZEVO_C2P (Contract-to-Payment)", level=2)
    add_table(
        doc,
        ["Entity set", "Navigations ($expand)", "Caller notes"],
        [
            ["PurchaseRequisitionItem", "_PurchaseOrderItem, _PurchaseContractItem, _Supplier", "Item-only (no PR header entity)."],
            ["PurchaseContract", "_Item, _Supplier", "Type field aliased to PurchaseContractTypeCode."],
            ["PurchaseContractItem", "_History, _PurchaseOrderItem", "Links to release orders."],
            ["PurchaseContractHistory", "_PurchaseOrder, _PurchaseOrderItem", "Release order history."],
            ["PurchaseOrder", "_Item, _Supplier", "Type field aliased to PurchaseOrderTypeCode."],
            ["PurchaseOrderItem", "_History, _AccountAssignment", "Links to PO history and cost/asset assignment."],
            ["PurchaseOrderHistory", "_GoodsMovement, _SupplierInvoice", "Filter PurchasingHistoryDocumentType: '1'=GR, '2'=IR."],
            ["PurchaseOrderAccountAssignment", "—", "RealEstateObject cast to char(8)."],
            ["SupplierInvoice", "_Item, _InvoicingParty", "MM logistics invoice header."],
            ["SupplierInvoiceItem", "_GoodsMovement", "MM logistics invoice item."],
            ["GoodsMovementDocument", "_Supplier", "Full DEX — caller MUST filter (e.g. PurchaseOrder ne '')."],
            ["BusinessPartner", "—", "Lean BP for $expand only. Use ZEVO_MD for full master."],
        ],
    )

    doc.add_heading("8.2 ZEVO_C2C (Contract-to-Cash)", level=2)
    add_table(
        doc,
        ["Entity set", "Navigations ($expand)", "Caller notes"],
        [
            ["SalesContract", "_Item, _SoldToParty", "SD contract header."],
            ["SalesContractItem", "_SoldToParty", "SD contract item."],
            ["SalesDocumentItem", "_ScheduleLine, _OutboundDeliveryItem, _BillingDocumentItem, _SoldToParty", "No separate SO header DEX; filter SDDocumentCategory eq 'C'."],
            ["SalesDocumentScheduleLine", "—", "Filter SDDocumentCategory eq 'C'."],
            ["OutboundDelivery", "_Item, _GoodsMovement, _SoldToParty, _ShipToParty", "Category 'J' restricted in CDS."],
            ["OutboundDeliveryItem", "—", "Partners live on OutboundDelivery header."],
            ["BillingDocumentItem", "_OutboundDelivery, _SoldToParty, _BillToParty", "Header fields are on the item."],
            ["GoodsMovementDocument", "_Customer", "Full DEX — caller MUST filter (e.g. DeliveryDocument ne '')."],
            ["BusinessPartner", "—", "Lean BP for $expand only. Use ZEVO_MD for full master."],
        ],
    )

    doc.add_heading("8.3 ZEVO_GENERALLEDGER (General Ledger)", level=2)
    add_table(
        doc,
        ["Entity set", "Navigations ($expand)", "Caller notes"],
        [
            ["GLAccountLineItem", "_CompanyCode, _GLAccount, _Ledger, _SourceLedger, _AccountingDocType, _HouseBank", "Key uses SourceLedger. Always filter CompanyCode, FiscalYear, SourceLedger, date. CostCenter and ProfitCenter are fields only (no $expand)."],
            ["CompanyCode", "—", "FI-local company master."],
            ["GLAccount", "—", "Keys include CompanyCode + ChartOfAccounts + GLAccount."],
            ["CostCenter / ProfitCenter", "—", "Separate lookup (time-dependent keys)."],
            ["Ledger", "—", "Leading-ledger master. Expand _Ledger from the line. Does not resolve extension ledgers."],
            ["LedgerSourceLedger", "—", "Source-ledger master (I_LedgerSourceLedger). Expand _SourceLedger from the line when SourceLedger is an extension ledger."],
            ["AccountingDocType / HouseBank", "—", "FI reference masters."],
        ],
    )

    doc.add_heading("8.4 ZEVO_MD (Master Data)", level=2)
    add_table(
        doc,
        ["Entity set", "Navigations ($expand)", "Caller notes"],
        [
            ["BusinessPartner", "_BPSupplier, _BPCustomer, _Bank", "Supports nested expand: _BPSupplier($expand=_Supplier),_BPCustomer($expand=_Customer),_Bank."],
            ["BusinessPartnerSupplier", "_Supplier", "Carries SupplierPlant, SupplierIsPlantRelevant (intercompany plant link)."],
            ["BusinessPartnerCustomer", "_Customer", "Carries Plant and TradingPartner (intercompany company/plant link)."],
            ["BusinessPartnerBank", "—", "Bank details; delta via BPBankDetailsChangeDate."],
            ["Supplier / Customer", "—", "Rich I_Supplier / I_Customer masters."],
            ["Product", "—", "ProductType aliased to ProductTypeCode."],
        ],
    )

    doc.add_heading("8.5 ZEVO_ORG (Organizational Structure)", level=2)
    add_para(
        doc,
        "Exposes 15 master entity sets (ControllingArea, CompanyCode, CostCenter, ProfitCenter, "
        "ValuationArea, Plant, StorageLocation, PurchasingOrganization, PurchasingGroup, "
        "SalesOrganization, DistributionChannel, Division, ShippingPoint, SalesOffice, SalesGroup), "
        "4 assignment edges (PlantPurchasingOrganization, SalesArea, SalesAreaPlant, ShippingPointPlant), "
        "and 8 language-dependent *Text entity sets.",
    )
    bullet(doc, "Language texts always use generic _Text: $expand=_Text($filter=Language eq 'E').")
    bullet(doc, "Plant → CompanyCode resolution: GET {org}/Plant?$expand=_ValuationArea($expand=_CompanyCode).")

    doc.add_heading("8.6 C_TRIALBALANCE_CDS (trial balance, SAP standard, OData V2)", level=2)
    add_para(
        doc,
        "SAP's released trial-balance service. It is an OData V2 service, not a ZEVO service, and "
        "it is not an entity of ZEVO_GENERALLEDGER. The data is the G/L account balance cube for the "
        "company code and ledger, with starting, debit, credit, and ending balances.",
    )
    add_code(
        doc,
        "https://{host}:{port}/sap/opu/odata/sap/C_TRIALBALANCE_CDS/C_TRIALBALANCE("
        "P_FromPostingDate=datetime'2026-01-01T00:00:00',P_ToPostingDate=datetime'2026-12-31T00:00:00')/Results"
        "?$filter=Ledger eq '0L' and CompanyCode eq '1710'"
        "&$select=CompanyCode,GLAccount,StartingBalanceAmtInCoCodeCrcy,DebitAmountInCoCodeCrcy,"
        "CreditAmountInCoCodeCrcy,EndingBalanceAmtInCoCodeCrcy&$format=json",
    )
    numbered(
        doc,
        [
            "Pass P_FromPostingDate and P_ToPostingDate as datetime literals in the entity path. The result set is read through /Results.",
            "Filter at least Ledger and CompanyCode. Without a filter the call can time out.",
            "Always send an explicit $select aggregation (for example CompanyCode, GLAccount, and the balance measures). Without it, the server can run into a timeout.",
            "Credits are returned as negative numbers, so the ending balance of a line is starting balance plus debit plus credit.",
            "Each row is one G/L account. The ending balances of all accounts in a company and ledger sum to 0.00 when the books balance; use that as a check.",
            "The entity key in the response is an internal identifier. Use the $select aggregation for totals rather than reading rows one by one.",
        ],
    )

    # 8. Cross-service joins
    doc.add_heading("9. Cross-service joins (client-side)", level=1)
    add_para(
        doc,
        "OData V4 does not allow $expand across separate service bindings. A calling application "
        "must join records across services in memory or in its staging database using these keys:",
    )
    add_table(
        doc,
        ["From service / entity", "Key field(s)", "To service / entity", "Target filter / join key"],
        [
            ["C2P PO / Contract / PR / GM", "Supplier (or InvoicingParty)", "ZEVO_MD BusinessPartner / Supplier", "BusinessPartner eq '{Supplier}'"],
            ["C2C SO / Delivery / Billing", "SoldToParty / BillToParty / ShipToParty", "ZEVO_MD BusinessPartner / Customer", "BusinessPartner eq '{Partner}'"],
            ["C2P / C2C Document items & GM", "Material or Product", "ZEVO_MD Product", "Product eq '{Material}'"],
            ["C2P GoodsMovementDocument (GR)", "MaterialDocument", "ZEVO_GENERALLEDGER GLAccountLineItem", "ReferenceDocumentType eq 'MKPF' and ReferenceDocument eq '{MaterialDocument}'"],
            ["C2P SupplierInvoice (LIV)", "SupplierInvoice", "ZEVO_GENERALLEDGER GLAccountLineItem", "ReferenceDocumentType eq 'RMRP' and ReferenceDocument eq '{SupplierInvoice}'"],
            ["C2C GoodsMovementDocument (GI)", "MaterialDocument", "ZEVO_GENERALLEDGER GLAccountLineItem", "ReferenceDocumentType eq 'MKPF' and ReferenceDocument eq '{MaterialDocument}'"],
            ["C2C BillingDocumentItem", "BillingDocument", "ZEVO_GENERALLEDGER GLAccountLineItem", "ReferenceDocumentType eq 'VBRK' and ReferenceDocument eq '{BillingDocument}'"],
            ["GL open item (K or D)", "ClearingJournalEntry (+ FiscalYear)", "ZEVO_GENERALLEDGER GLAccountLineItem", "AccountingDocument eq '{ClearingJournalEntry}' (payment doc, often KZ/DZ)"],
            ["Any document with Plant", "Plant", "ZEVO_ORG Plant", "Plant eq '{Plant}' with $expand=_ValuationArea($expand=_CompanyCode)"],
        ],
    )

    # 10. Release scope
    doc.add_heading("10. Release scope and differences", level=1)
    add_para(
        doc,
        "This guide describes one release: SAP S/4HANA 2023 FPS02, on the S4CORE 108 line, deployed from "
        "branch compat/s4-2023-fps02. Check $metadata on the system before relying on a field.",
    )
    add_table(
        doc,
        ["Item", "What a caller must expect on this release"],
        [
            ["Purchase order history", "No ReferenceDocumentItem. Use ReferenceDocument and the other keys."],
            ["Purchase requisition item", "No RequestedQuantity and no BaseUnit."],
            ["Business partner roles", "Slimmer I_BusinessPartnerCustomer / I_BusinessPartnerSupplier fields."],
            ["Sales contract, sales-order item, schedule line", "Organization and partner fields are omitted. $expand=_SoldToParty is not available on SalesContract, SalesDocumentItem, or BillingDocumentItem; use ZEVO_MD for the partner."],
            ["Billing document item", "Based on C_BillingDocumentItemBasicDEX; no CreatedByUser on the item."],
            ["GL line items (ZEVO_FI_GLAcctLineItem)", "Adds reversal, item text, assignment, value date, asset (FixedAsset, MasterFixedAsset), product, sales document, and invoice reference fields. ProfitabilitySegment is not available."],
            ["Trial balance (C_TRIALBALANCE_CDS)", "Standard SAP service, OData V2. Path /sap/opu/odata/sap/C_TRIALBALANCE_CDS/."],
        ],
    )

    # 10. Error handling
    doc.add_heading("11. Error handling and common pitfalls", level=1)
    add_table(
        doc,
        ["Symptom / HTTP status", "Likely cause", "What the caller should do"],
        [
            ["401 Unauthorized", "Missing or invalid credentials, or wrong sap-client.", "Verify Basic/OAuth credentials and sap-client parameter."],
            ["403 Forbidden", "User lacks S_SERVICE / CDS authorization objects (DCL #CHECK).", "Grant the required business/CDS authorizations in PFCG."],
            ["404 Not Found", "Service binding not published or wrong service/entity path.", "Check {base}/$metadata and verify SRVB is published in ADT."],
            ["400 Bad Request (unknown property / nav)", "Missing leading underscore on $expand (e.g. GLAccount instead of _GLAccount), unaliased *Type instead of *TypeCode, or field absent on this S/4HANA release.", "Check $metadata for exact property and navigation names."],
            ["Empty result when ID exists", "Missing SAP leading zeros in $filter string literal.", "Pad numeric SAP IDs to their internal length (e.g. 10 chars for BP/G/L/SO/Billing)."],
            ["Timeout / 500 on large tables", "Unbounded query on GLAccountLineItem or GoodsMovementDocument.", "Add mandatory $filter keys, reduce $top (e.g. 500), and retry with exponential backoff."],
        ],
    )

    # 11. Checklist & Rebuild
    doc.add_heading("12. Pre-flight checklist and document rebuild", level=1)
    numbered(
        doc,
        [
            "Fetch {base}/$metadata for each service you plan to call and confirm all required entity sets and fields exist on the target release.",
            "Configure HTTPS, authentication, sap-client, and Accept: application/json.",
            "Enforce $top and @odata.nextLink (or $orderby + $skip) on every collection call.",
            "Apply mandatory scope filters on GLAccountLineItem and GoodsMovementDocument.",
            "Persist delta watermarks per entity set and upsert by OData key fields.",
            "Implement client-side joins across bindings using the key matrix in Section 9.",
        ],
    )
    add_para(
        doc,
        "Rebuild this Word document from the repository root with: "
        "python3 docs/samples/ic/build_odata_v4_caller_guide_docx.py",
        size=9.5,
        space_before=6,
    )

    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
