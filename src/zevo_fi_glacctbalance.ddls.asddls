@AbapCatalog.sqlViewName: 'ZEVOFIGLBAL'
@AbapCatalog.compiler.compareFilter: true
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'G/L Account Balance (Trial Balance)'
@ObjectModel.usageType: { serviceQuality: #D, sizeCategory: #XXL, dataClass: #TRANSACTIONAL }
define view ZEVO_FI_GLAcctBalance
  with parameters
    P_FromPostingDate : abap.dats,
    P_ToPostingDate   : abap.dats
  as select from I_GLAcctBalanceCube(
                   P_FromPostingDate: $parameters.P_FromPostingDate,
                   P_ToPostingDate:   $parameters.P_ToPostingDate )
  association [0..1] to ZEVO_FI_CompanyCode as _CompanyCode
    on $projection.CompanyCode = _CompanyCode.CompanyCode
  association [0..1] to ZEVO_FI_LedgerSourceLedger as _SourceLedger
    on $projection.SourceLedger = _SourceLedger.SourceLedger
  association [0..1] to ZEVO_FI_GLAccount as _GLAccount
    on $projection.CompanyCode = _GLAccount.CompanyCode
   and $projection.ChartOfAccounts = _GLAccount.ChartOfAccounts
   and $projection.GLAccount = _GLAccount.GLAccount
{
  key Ledger,
  key CompanyCode,
  key FiscalYear,
  key SourceLedger,
  key FiscalPeriod,
  key cast( GLAccount as abap.char(10) ) as GLAccount,
      ChartOfAccounts,
      CompanyCodeCurrency,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      sum( DebitAmountInCoCodeCrcy )  as DebitAmountInCoCodeCrcy,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      sum( CreditAmountInCoCodeCrcy ) as CreditAmountInCoCodeCrcy,
      // Ending balance is not summed. I_GLAcctBalanceCube needs a last-value
      // aggregation on FiscalPeriodDate, which this extract does not do.
      _CompanyCode,
      _SourceLedger,
      _GLAccount
}
group by
  Ledger,
  CompanyCode,
  FiscalYear,
  SourceLedger,
  FiscalPeriod,
  GLAccount,
  ChartOfAccounts,
  CompanyCodeCurrency
