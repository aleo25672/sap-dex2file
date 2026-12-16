@AbapCatalog.sqlViewName: 'ZEVOFISRCLDGR'
@AbapCatalog.compiler.compareFilter: true
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Source Ledger (General Ledger)'
@ObjectModel.usageType: { serviceQuality: #D, sizeCategory: #S, dataClass: #MASTER }
define view ZEVO_FI_LedgerSourceLedger
  as select from I_LedgerSourceLedger
{
  key SourceLedger
}
