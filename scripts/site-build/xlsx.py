from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
import datetime as dt

wb = Workbook(); ws = wb.active; ws.title = 'Inventory'
H = ['Item name','Category','Status','Assigned to','Location','Vendor','Serial or reference','Purchase date','Cost','Renewal or expiry date','Days left','Alert','Billing','Notes']
W = [30,20,12,18,16,18,20,14,12,20,10,16,12,40]
ws.append(H)
hdr = PatternFill('solid', fgColor='0F766E')
for i, w in enumerate(W, 1):
    c = ws.cell(1, i); c.font = Font(bold=True, color='FFFFFF'); c.fill = hdr; c.alignment = Alignment(vertical='center', wrap_text=True)
    ws.column_dimensions[c.column_letter].width = w
ws.row_dimensions[1].height = 30
today = dt.date(2026, 12, 5)
D = lambda n: today + dt.timedelta(days=n)
samples = [
 ('Reception laptop (example)','Computer (laptop / desktop)','In use','Sam Lee','Head office','Dell','ABC1234',D(-900),1450,D(195),'One-time','3 yr ProSupport warranty'),
 ('Microsoft 365 Business Standard (example)','SaaS subscription (M365, Google, Adobe…)','In use','IT','Cloud','Microsoft','Tenant: contoso',D(-340),2700,D(25),'Annual','20 seats, 18 used'),
 ('company.ca domain (example)','Domain name','In use','IT','Namecheap','Namecheap','company.ca',D(-700),25,D(80),'Annual','Auto-renew on, card ending 4417'),
 ('Website SSL certificate (example)','SSL / TLS certificate','In use','IT','Web host',"Let's Encrypt",'www.company.ca',D(-60),0,D(-2),None,'Auto-renew failed, check host'),
 ('Firewall support contract (example)','Support / maintenance contract','In use','IT','Server room','Fortinet','FG60F-XXXX',D(-300),620,D(400),'Annual','60 days notice to cancel'),
]
for r, s in enumerate(samples, 2):
    vals = list(s[:9]) + [s[9], None, None, s[10], s[11]]
    for c, v in enumerate(vals, 1): ws.cell(r, c, v)
LAST = 500
for r in range(2, LAST + 1):
    ws.cell(r, 11, f'=IF(J{r}="","",J{r}-TODAY())')
    ws.cell(r, 12, f'=IF(J{r}="","",IF(J{r}<TODAY(),"EXPIRED",IF(J{r}-TODAY()<=30,"DUE IN 30 DAYS",IF(J{r}-TODAY()<=90,"DUE IN 90 DAYS","OK"))))')
    ws.cell(r, 8).number_format = 'yyyy-mm-dd'; ws.cell(r, 10).number_format = 'yyyy-mm-dd'
    ws.cell(r, 9).number_format = '$#,##0.00'; ws.cell(r, 11).number_format = '0'
    ws.cell(r, 14).alignment = Alignment(wrap_text=True, vertical='top')
rng = f'A2:N{LAST}'
ws.conditional_formatting.add(rng, FormulaRule(formula=['$L2="EXPIRED"'], fill=PatternFill('solid', fgColor='FEE2E2'), font=Font(color='991B1B', bold=True)))
ws.conditional_formatting.add(rng, FormulaRule(formula=['$L2="DUE IN 30 DAYS"'], fill=PatternFill('solid', fgColor='FEF3C7')))
ws.conditional_formatting.add(rng, FormulaRule(formula=['$L2="DUE IN 90 DAYS"'], fill=PatternFill('solid', fgColor='E0F2FE')))
cats = ['Computer (laptop / desktop)','Monitor / dock / peripheral','Printer / copier / scanner','Phone / tablet','Extended warranty / coverage','Other hardware','Physical server','Virtual machine','Network device (firewall / switch / AP)','Storage (NAS / SAN)','UPS / battery backup','Backup / disaster recovery','Software license','SaaS subscription (M365, Google, Adobe…)','Security service (EDR, email filter, MFA)','Cloud / hosting account','Domain name','SSL / TLS certificate','Support / maintenance contract','Internet / telecom circuit','Phone system / VoIP','Equipment lease / rental','Compliance / cyber insurance / audit','Recurring IT task']
cs = wb.create_sheet('Categories')
cs.append(['Category','Date to put in "Renewal or expiry date"'])
nd = ['Warranty end date','Warranty end date','Warranty or lease end','Contract or warranty end','Coverage end date','Warranty end date','Warranty or support end','OS end of support','Support contract end','Warranty end date','Battery replacement due','Subscription renewal','Renewal date (or notice date)','Renewal date (or notice date)','Subscription renewal','Renewal date','Registration expiry','Certificate expiry','Notice date to cancel','Contract end or notice date','Contract end','Lease end or notice date','Due date','Next due date']
notes = dict(zip(cats, nd))
for c in cats: cs.append([c, notes[c]])
for i, w in enumerate([42, 40], 1): cs.column_dimensions['AB'[i-1]].width = w
for c in cs[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = hdr
dv = DataValidation(type='list', formula1=f'=Categories!$A$2:$A${len(cats)+1}', allow_blank=True); ws.add_data_validation(dv); dv.add(f'B2:B{LAST}')
dv2 = DataValidation(type='list', formula1='"In use,Spare / in storage,In repair,Retired"', allow_blank=True); ws.add_data_validation(dv2); dv2.add(f'C2:C{LAST}')
dv3 = DataValidation(type='list', formula1='"One-time,Monthly,Annual,Multi-year"', allow_blank=True); ws.add_data_validation(dv3); dv3.add(f'M2:M{LAST}')
ws.freeze_panes = 'B2'; ws.auto_filter.ref = f'A1:N{LAST}'
hs = wb.create_sheet('How to use')
lines = ['IT Asset and Renewal Tracker, free template from RenewalWatch (renewalwatch.ca)','',
 '1. Delete the five example rows on the Inventory tab, or overwrite them.',
 '2. Add one row per item: laptops, servers, software subscriptions, domains, SSL certificates, contracts.',
 '3. Always fill in "Renewal or expiry date". Days left and Alert calculate automatically.',
 '4. For contracts with a cancellation notice period, enter the notice date, not the end date.',
 '5. Use the filter on Days left (smallest to largest) to see what is coming up next.',
 '6. Row colours: red = expired, yellow = due in 30 days, blue = due in 90 days.',
 '7. Never store passwords or license keys here. Use a password manager.',
 '8. Review this sheet on the first Monday of every month.','',
 'Want automatic email reminders instead? RenewalWatch is free for up to 25 items: https://www.renewalwatch.ca',
 'On RenewalWatch Pro you can import this sheet: delete the example rows, save the Inventory tab as CSV, then use Settings > Import CSV.']
for l in lines: hs.append([l])
hs.column_dimensions['A'].width = 110; hs['A1'].font = Font(bold=True, size=14)
hs['A12'].font = Font(bold=True, color='0F766E')
wb.active = 0
wb.save('/home/claude/renewalwatch/downloads/it-asset-renewal-tracker.xlsx')
print('saved')
