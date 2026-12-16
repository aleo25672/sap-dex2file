# Session readme

Record of the work done in this session: four sample-data use cases, and the SAP GUI path used to take one live purchase requisition through approval, purchase order, goods receipt, supplier invoice, and payment.

Company code throughout the live process is **1710**.

## Repository use cases

ZEVO writes one CDS view per file. The use cases show how to correlate those files. Each one is a Word document with the sample rows inside it. The extracts and the correlated subset sit next to the document.

| Use case | Word document | Reference | Sample pack |
|----------|---------------|-----------|-------------|
| Contract to Payment | [CONTRACT_TO_PAYMENT.docx](CONTRACT_TO_PAYMENT.docx) | Contract **4600000041**, release PO **4500002146** | [samples/c2p](samples/c2p) |
| Order to Cash | [ORDER_TO_CASH.docx](ORDER_TO_CASH.docx) | Sales order **6321** (`0000006321`) | [samples/o2c](samples/o2c) |
| Requisition to Payment 1 | [REQUISITION_TO_PAYMENT_1.docx](REQUISITION_TO_PAYMENT_1.docx) | Requisition **10001624**, PO **4500002147**. No contract | [samples/r2o](samples/r2o) |
| Requisition to Payment 2 | [REQUISITION_TO_PAYMENT_2.docx](REQUISITION_TO_PAYMENT_2.docx) | Requisition **10001634**, contract **4600000042**, PO **4500002148** | [samples/rtp](samples/rtp) |
| Intercompany resale | [INTERCOMPANY_RESALE.docx](INTERCOMPANY_RESALE.docx) | Case 1 billing **90005786**. Case 2 sales order **6323**, billing **90005787** | Posted in SAP. No extract pack |
| GL anomaly replication | [GL_ANOMALY_REPLICATION_GUIDE.docx](GL_ANOMALY_REPLICATION_GUIDE.docx) | Manual journals **100000001** through **100000022**, plus the purchase-to-pay faults | Posted in SAP. No extract pack |
| Open periods | [OPEN_PERIODS_GUIDE.docx](OPEN_PERIODS_GUIDE.docx) | **OB52**, **MMRV** / **MMPV**, and the asset year for company codes **1710** and **1010** | Procedure used in this system |
| OData V4 caller guide | [ODATA_V4_CALLER_GUIDE.docx](ODATA_V4_CALLER_GUIDE.docx) | Caller reference for **ZEVO_C2P**, **ZEVO_C2C**, **ZEVO_GENERALLEDGER**, **ZEVO_MD**, and **ZEVO_ORG** | Reference guide |

The Word documents use the same 13 chapters: Purpose, Document flow, Business partner, Source document, Follow-on document, Goods movement, Invoice, Accounting, Quantity and amount reconciliation, Clearing, How the documents are correlated, Extract calls for this reference, and Sample-data files.

Download a document from GitHub while signed in to an account that can read this private repository. On the file page, use **Download**.

- https://github.com/aleo25672/sap-dex2file/blob/main/docs/CONTRACT_TO_PAYMENT.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/ORDER_TO_CASH.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/REQUISITION_TO_PAYMENT_1.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/REQUISITION_TO_PAYMENT_2.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/INTERCOMPANY_RESALE.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/GL_ANOMALY_REPLICATION_GUIDE.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/OPEN_PERIODS_GUIDE.docx
- https://github.com/aleo25672/sap-dex2file/blob/main/docs/ODATA_V4_CALLER_GUIDE.docx

### Contract to Payment

Supplier **0001000559**, EVOLVER DOMESTIC SUPPLIER 1. Currency USD.

| Step | Document | Amount |
|------|----------|--------|
| Quantity contract 4600000041 | Items TG20, TG11, and unreleased TG10 | Targets 150, 200, and 100 |
| Release PO 4500002146 | Item 00020 orders 15 TG20; item 00010 orders 10 TG11 | 315.00 |
| Goods receipts | 5000002931 (3), 5000002940 (7), 5000002941 (3), movement 101 | Received quantity equals invoiced quantity |
| Supplier invoices | 5100001598 (120.00) and 5100001599 (40.50) | Journals 5100000000 and 5100000001 |
| Payment 1500000000 | Document type KZ, posting date 20261006 | 160.50. Vendor balance on 21100000 is 0.00 |

The logistics number and the FI number are different. Material document `5000002931` posts to accounting document `5000000001`. Supplier invoice `5100001598` posts to accounting document `5100000000`. Join on `ReferenceDocument`.

The first journal extract had no payment. The extract `I_GLAccountLineItemRawData` bounded `20261006_104841` added payment **1500000000**: credit G/L **0011002000** (external 11002000) and debit vendor **0021100000**. `ClearingAccountingDocument` on both invoice vendor lines is `1500000000`.

Rebuild the seed and the Word file from the repository root:

```bash
python3 docs/samples/c2p/build_seed.py
python3 docs/samples/c2p/build_use_case_docx.py
```

`source/` holds the extracts as received. `seed/` and `correlation.json` hold only the rows for this contract and PO. The journal source file is Windows-safe UTF-8. Two other source files in the Contract-to-Payment pack, business partner and goods-movement reference-document texts, are Windows-1252; the seed files are UTF-8.

### Order to Cash

Customer **0001000569**, Performance bike ltd. Sales organization 1710, distribution channel 10. Currency USD. Order net value **14,800.00**.

| Step | Document | What happened |
|------|----------|----------------|
| Sales order 0000006321 | Type TA, customer PO PO.51026.569 | 76 × MZ-TG-Y240 at 160.00 and 22 × MZ-TG-Y200 at 120.00 |
| Delivery 0080006423 | First partial delivery | 15 Y240 and 7 Y200, picked and goods issued |
| Goods issue 4900008955 | Movement 601, journal 4900000004 | Stock to cost of goods sold, 1,778.19 |
| Billing 0090005785 | Type F2, journal 9400000001 | Net 3,240.00 (2,400.00 + 840.00) |
| Receipt 1400000000 | Type DZ, posting date 20261006 | 3,240.00 clears receivable 12120000. Balance 0.00 |
| Delivery 0080006426 | Created 20261006 | Remaining 61 Y240 and 15 Y200. Not picked, issued, or billed |

Gross margin on the billed part is **1,461.81**. **11,560.00** of the order is still to be delivered and billed.

Billing document `0090005785` posts to accounting document `9400000001`. Material document `4900008955` posts to accounting document `4900000004`. The incoming payment has no sales-document number; the billing receivable points at it through `ClearingAccountingDocument`.

```bash
python3 docs/samples/o2c/build_seed.py
python3 docs/samples/o2c/build_use_case_docx.py
```

`I_Customer` in `source/` is Windows-1252. `I_GLAccount` for this pack is read from the Contract-to-Payment full extract.

## Live process: requisition 10001624 through payment

This part was done in the SAP system, not by a new extract. The chain was:

**Purchase requisition approved → purchase order → goods receipt → supplier invoice posted.**

Payment of that invoice is transaction **F-53**, described at the end. The session confirmed the invoice post. It did not confirm a payment document number.

### 1. Approve the purchase requisition

Purchase requisition **10001624**.

| Item | Account assignment | Material | Quantity |
|------|--------------------|----------|----------|
| 10 | A (asset) | LAPTOP MACBOOK PRO | 20 PC |
| 20 | A (asset) | KEYBOARD | 20 PC |

The **Approval Details** tab showed **Release of Purchase Requisition Item**, first **Ready**, then **In Process**. Processor and recipient: **Franz Musterman**.

What did not work:

- The release button on the requisition returned **Item 00010 not covered by a release strategy**. This requisition uses flexible workflow, so that classic release button has nothing to release.
- Transaction **SBWP** returned **You are not authorized to use transaction SBWP** (message **S#077**) for the logged-on user.
- Double-clicking the inbox row opens the requisition. That screen has no **Approve** button.

What worked: the inbox list titled **Release PR Item**, with one row per item:

- `Approve Purchase Requisition 10001624 00010`
- `Approve Purchase Requisition 10001624 00020`

Select the row with a single click. **Approve** is on that inbox row (toolbar tooltip, or the preview links under the list). Approving both items released the requisition. The purchase order and the goods receipt were then posted.

### 2. Supplier invoice, first attempt

Posting the invoice failed with:

**You cannot post to asset in company code 1710 fiscal year 2026.**

Account assignment **A** posts the invoice value to a fixed asset. The goods receipt can succeed; the value hits the asset at invoice verification. Asset Accounting for company code **1710**, ledger **0L**, had **Highest F.Year 2024**, so 2026 was not open.

Book depreciation area **01** was closed only through **2022**. Areas **90** to **93** were closed through **2024**.

### 3. Open the asset year

These transactions and programs are not in this system: **AJRW**, **FAA_FISCAL_YEAR_CHANGE**, **RAJAWE00**.

**AJAB** / program **RAJABS00** is year-end closing. It does not raise **Highest F.Year**. A test close of 2024 reported that 2024 was already closed for ledger **0L**, and that the closed year on depreciation area **01** was invalid.

The close of the missing year succeeded in this order:

1. **AFAB** for company code **1710**, for the fiscal year being closed, through period **12**. The test run processed 40 assets with no errors. The update run must be started with **Program → Execute in Background**. Online execution returns **This processing can only be carried out as background processing**. Follow the job in **SM37**.
2. **RAJABS00** test run. The first test stopped with **Contains assets with depreciation not posted completely**. After depreciation was posted, **Other error** was **No** and the detail list was empty.
3. **RAJABS00** again for the same year with **Test Run** cleared. Area **01** then showed closed fiscal year **2023** (last day 12/31/2023).
4. Area **01** was closed through **2024** from the asset company-code screen: tick **Select** on row **1 Book Depreciation**, then **Close** (the button above the table, next to **Reopen**).

**FAGLGVTR** (balance carryforward) then raised **Highest F.Year** from **2024** to **2025**. The log had no errors. Warnings that can be ignored for this step:

- Predictive ledgers **0C** and **0E** are not included in the carryforward.
- Postings to 2024 during the run may lead to incorrect results.
- `ACDOCA-GLACCOUNT_TYPE` in ledgers **0L** and **2L** differs from G/L master data.

Carry forward once more, into **2026**, and confirm **Highest F.Year** is **2026** in transaction **OAAQ** (ledger **0L** and ledger **2L**) before posting an asset invoice dated in 2026.

The supplier invoice was posted after this year-opening work.

### 4. Pay the invoice

Transaction **F-53**, Post Outgoing Payment.

1. Company code **1710**, posting date, and the invoice currency.
2. Bank G/L **11002000**. That is the account credited on the earlier vendor payment in this company code.
3. Payment amount and the vendor from the invoice. The purchase-order item showed vendor **1000579**.
4. **Process open items**, select the invoice, and post when the balance is **0**.

The payment document type is **KZ**. It debits the vendor and clears the invoice.

## Requisition to Payment 1

No contract. Extract run `20261007_121746`, journal `20261007_143416`. Purchase requisition **0010001624** (LAPTOP MACBOOK PRO 20 × 2,000.00 and KEYBOARD 20 × 150.00, account assignment A) is purchase order **4500002147**, total **43,000.00** USD, supplier **0001000579**. Both items are assigned to asset **000000600004** and G/L **0016014000**. Goods receipts and invoice **5100001600** (21,500.00, reference SUPP.INV.0003, journal **5100000002**) cover 10 of 20 on each item. Payment **1500000001** (KZ, 20261013) clears that vendor line. Ten of each item remain open.

```bash
python3 docs/samples/r2o/build_seed.py
python3 docs/samples/r2o/build_use_case_docx.py
```

## Requisition to Payment 2

With a contract. Extract run `20261007_142521`. Purchase order **4500002148** is a release of contract **4600000042**, created from requisition **0010001634**. Supplier **0001000579**, Office equipment supplier domestic 1. Account assignment **K**, cost center **0017100100**, G/L **0054400000**.

| Step | Document | Values |
|------|----------|--------|
| Requisition 0010001634 | Processing status K | Paper 1,000 at 5.00 and toner 100 at 25.00 |
| Contract 4600000042 | Type CWK, valid through 20271231 | Same quantities. Prices 4.90 and 24.20 |
| Purchase order 4500002148 | Release on 20261007 | 20 paper (98.00) and 5 toner (121.00). Total 219.00 |
| Goods receipt 5000002952 | Movement 101, 20261009 | The full release quantity |
| Invoice 5100001601 | SUPP.INV.0004, journal 5100000003 | Item amounts 98.00 and 121.00, plus 2.00. Header gross 221.00 |
| Payment 1500000002 | Type KZ, 20261013 | 221.00. Clears the vendor line. Balance 0.00 |

The requisition item does not store the contract number. The purchase-order item and the contract history do. The contract still has 980 paper and 95 toner not released. Goods receipt 5000002952 posts to accounting document **5000000004** (expense 54400000, GR/IR 21120000). Journal extract `I_GLAccountLineItemRawData` bounded `20261007_143416`.

```bash
python3 docs/samples/rtp/build_seed.py
python3 docs/samples/rtp/build_use_case_docx.py
```

## Business partner mapping

A business partner number does not say whether the partner is a plant or a company. The grouping only decides the number range. The map is stored in master data and in two customizing tables.

| Relationship | Where it is stored | Where you read it |
|--------------|--------------------|-------------------|
| This supplier represents a plant | Supplier general data, field **Plant** (`LFA1-WERKS`). Extract field `SupplierPlant`. | **BP**, role **Supplier**, **Supplier: General Data** |
| This customer represents a plant | Customer general data, field **Plant** (`KNA1-WERKS`). | **BP**, role **Customer**, **Customer: General Data** |
| This partner represents a company | **Trading partner** (`LFA1-VBUND`, `KNA1-VBUND`). | **BP**, **Control** |
| Company code of a plant | Valuation area of the plant (`T001W-BWKEY`) and its company code (`T001K-BUKRS`). | Assign plant to company code |
| Companies that can post to this partner | Supplier company code (`LFB1`) and customer company code (`KNB1`). | **BP**, **Supplier (Fin. Accounting)** or **FI Customer**, **Company Code** |
| Customer used when another plant ships to this plant | Customer of the plant (`T001W-KUNNR`). Sales area: `T001W-VKORG`, `VTWEG`, `SPART`. | **SPRO** → Set up Stock Transport Order → Define Shipping Data for Plants |
| Customer invoiced when another company ships for this sales organization | Internal customer of the sales organization (`TVKO-KUNNR`). | **SPRO** → Billing → Intercompany Billing → Define Internal Customer Number by Sales Organization |

A company code on the financial view means that company can post to the partner. The company the partner represents is the trading partner. The plant the partner represents is the **Plant** field.

## Intercompany resale

Company **1710** sells trading good **TG11** to company **1010**. The Word document has two posted scenarios and the same 13 chapters as the extract use cases. There is no CSV pack. The generic partner map is in the section above.

Case 1 leaves the differences in place: purchase order **4500002162** at **27.00 USD**, customer invoice **90005786** at **203.76 EUR**, and tax only on vendor invoice **5100001607**. Case 2 buys 5 pieces from supplier **1000559** at **13.50 USD**, then sells them at **25.00 EUR**. Sales order **6323** and purchase order **4500002165** both carry **125.00 EUR**. Customer invoice **90005787** is **125.00 EUR**. Vendor invoice **5100001610** is **148.75 EUR** because of **23.75 EUR** input tax.

The partners used in these two cases:

| Number | Name | Represents | How it was identified |
|--------|------|------------|------------------------|
| **BP1710** | Plant 1, Palo Alto | Plant **1710**, as a vendor | In **BP**, role Supplier, **Supplier: General Data**, field **Plant** is **1710**. The supplier extract field `SUPPLIERPLANT` is **1710**. Company code **1010** and purchasing organization **1010** are maintained on this vendor. |
| **0017401710** | SAP SE | Company code **1710**, as a vendor | Search term **COMP1710**. Address 3475 Deer Creek, Palo Alto. Vendor invoice **5100001607** posted to this number. The purchase order had been entered with **BP1710**. |
| **10401010** | Buchungskreis 1010 als Geschäftspartner | Company code **1010**, as a customer | The name means company code 1010 as business partner. Country DE, Walldorf, trading partner **1010**. Billing document **90005786** uses this payer. |
| **10411010** | Werk 1010 als Geschäftspartner | Plant **1010**, as a customer | Customer general data, field **Plant** is **1010**. This account had no open item for billing document **90005786**. |

```bash
python3 docs/samples/ic/build_use_case_docx.py
```

## File map

```text
docs/CONTRACT_TO_PAYMENT.docx          Contract-to-Payment use case
docs/CONTRACT_TO_PAYMENT.md            Same walkthrough in markdown
docs/ORDER_TO_CASH.docx                Order-to-Cash use case
docs/REQUISITION_TO_PAYMENT_1.docx     Requisition to Payment 1, no contract
docs/REQUISITION_TO_PAYMENT_2.docx     Requisition to Payment 2, via contract 4600000042
docs/INTERCOMPANY_RESALE.docx          Company 1710 sells TG11 to company 1010, two scenarios
docs/GL_ANOMALY_REPLICATION_GUIDE.docx How the posted company 1710 anomaly cases were created
docs/OPEN_PERIODS_GUIDE.docx           Finance, materials, and asset periods for 1710 and 1010
docs/ODATA_V4_CALLER_GUIDE.docx        Caller reference guide for the ZEVO OData V4 Web APIs
docs/samples/c2p/                      Contract 4600000041 / PO 4500002146
docs/samples/o2c/                      Sales order 6321
docs/samples/r2o/                      Requisition 10001624 / PO 4500002147
docs/samples/rtp/                      Requisition 10001634 / contract 4600000042 / PO 4500002148
docs/samples/ic/                       Builder for the intercompany resale Word document
docs/README.md                         This file
```
