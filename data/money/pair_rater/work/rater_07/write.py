import csv
J = """p1381|same|high|Same union PAC; differs only in punctuation and spacing.
p1382|unsure|low|Same account name with an unexplained '- S' suffix that may mark a separate account.
p1383|same|medium|Distinctive name (uncommon surname Reason); one adds a middle initial.
p1384|same|high|Differs only by the VA abbreviation.
p1385|different|medium|Common name; spelling of O'Connor differs only in punctuation.
p1386|different|medium|Common name, likely two people.
p1387|same|high|Differs only by L.L.C.
p1388|same|high|Spelling variant plus acronym in brackets.
p1389|same|medium|Company and its own state contribution fund.
p1390|same|high|Association and its PAC with registration number.
p1391|same|medium|Same committee name with 'Candidate Committee' added.
p1392|different|medium|Common name, likely two people.
p1393|same|low|Fairly uncommon surname Shepley; one adds a middle initial.
p1394|same|medium|Association and its PAC.
p1395|different|low|Fairly common name.
p1396|unsure|low|Fairly common name; one includes an extra middle or maiden name.
p1397|same|high|Differs only by Company/Co and Virginia/Va abbreviations.
p1398|different|high|Different surnames (Gilliam vs Williams).
p1399|same|high|Same PAC with a registration number added.
p1400|same|high|Differs only by the Assoc. abbreviation.
p1401|unsure|low|Moderately common name.
p1402|different|high|Different trades (asphalt vs spirits).
p1403|unsure|low|Same processor name but one entry is on behalf of FedEx and the other is unspecified.
p1404|unsure|low|Moderately uncommon surname; one adds a middle initial.
p1405|different|high|A party committee vs the county government.
p1406|same|high|Association and its PAC; abbreviation and typo.
p1407|same|high|Plain typo of Fralin.
p1408|same|high|Typos in the same committee name.
p1409|same|high|Company and its PAC; typo in Behring.
p1410|different|medium|Keeley and Kelley are both real surnames.
p1411|same|medium|Association and its own PAC.
p1412|different|medium|Common name, likely two people.
p1413|same|medium|Same union PAC, shortened name.
p1414|same|medium|Same company with Amazon.com and LLC added.
p1415|same|high|Differs only by the VA abbreviation.
p1416|different|medium|Common name, likely two people.
p1417|same|high|Company and its own PAC.
p1418|same|high|Typo in Practitioners; PAC added.
p1419|same|medium|Same group with Association dropped.
p1420|same|high|Differs only by Govt. abbreviation.
p1421|same|high|Society and its PAC in brackets.
p1422|same|high|Association and its PAC with registration number.
p1423|same|high|Same PAC with its former name noted.
p1424|same|high|Same association with Companies and acronym added.
p1425|different|medium|A transmission subsidiary vs the parent company.
p1426|same|high|Same local; differs only by 'No.'
p1427|same|medium|Same company PAC with federal committee wording added.
p1428|same|high|Same committee with 'Company of' added.
p1429|same|high|Franchises is a typo of Franchisees.
p1430|different|high|Different groups (maritime vs apartment).
p1431|same|medium|Same employee fund, name shortened.
p1432|same|high|Same CWA committee; one word dropped.
p1433|unsure|low|Moderately common name.
p1434|unsure|low|Moderately common name, same middle initial.
p1435|different|medium|Common name, likely two people.
p1436|same|high|Distinctive name.
p1437|same|medium|Distinctive name.
p1438|same|high|Acronym in brackets added.
p1439|same|medium|Same company with Co USA.
p1440|same|high|Same SMART Transportation Division PAC.
p1441|different|high|Different groups (realtors vs retailers).
p1442|same|medium|Same district with non-federal account label.
p1443|different|medium|Different Everytown committees (Victory Fund vs Action Fund).
p1444|same|medium|Distinctive name.
p1445|same|high|Distinctive name; middle initial vs full middle name.
p1446|same|high|Association and its PAC; typo.
p1447|unsure|low|Apartment Association vs Apartment Management Association may be different groups.
p1448|unsure|low|Moderately uncommon name.
p1449|different|high|Different trades (bankers vs loggers).
p1450|same|medium|Distinctive surname; one adds a middle initial.
p1451|same|high|Typo in Maldonado.
p1452|same|high|Distributing vs Distribution, same company.
p1453|same|high|Same candidate committee, shortened.
p1454|same|medium|Company and its employees PAC.
p1455|same|medium|Distinctive name with same middle initial.
p1456|different|high|Different middle initials.
p1457|same|medium|Distinctive name.
p1458|different|medium|Common name, likely two people.
p1459|same|medium|Fairly distinctive name; differs only in capitals.
p1460|different|high|A beverage company vs the beverage association PAC.
p1461|same|medium|Distinctive name.
p1462|same|high|Same PAC; 'the' and acronym differ.
p1463|same|high|Funds vs Fund.
p1464|same|high|Sport vs Sports, Inc. added.
p1465|same|medium|Distinctive name.
p1466|same|high|Society and its PAC.
p1467|same|medium|Same company with management co and LLC.
p1468|unsure|low|Moderately common name.
p1469|same|high|LCC is a typo of LLC.
p1470|unsure|low|Moderately common name; one adds a middle initial.
p1471|same|medium|Distinctive name.
p1472|same|high|Association and its PAC.
p1473|same|low|Fairly uncommon name.
p1474|same|medium|Same company with North America added.
p1475|different|medium|Common name, likely two people.
p1476|same|high|Same chamber PAC.
p1477|same|medium|Same PAC with extra wording.
p1478|same|high|Association and its PAC; abbreviations.
p1479|same|medium|Plain typo of a distinctive surname.
p1480|same|high|Resports is a typo of Resorts.
p1481|same|high|Acronym in brackets added.
p1482|same|medium|Clean VA as short form of Clean Virginia.
p1483|same|high|Abbreviations and ampersand only.
p1484|different|high|Very common name.
p1485|different|medium|Common name, likely two people.
p1486|same|high|Spacing only.
p1487|same|low|Fairly uncommon name.
p1488|different|medium|Common name, likely two people.
p1489|different|low|Fairly common name.
p1490|same|high|Abbreviations of the same PAC.
p1491|same|low|Fairly uncommon name.
p1492|same|high|Typos in the same committee name.
p1493|same|high|Sharpe is a typo of Sharp.
p1494|different|low|Fairly common name.
p1495|different|high|Johnston and Johnson are both real surnames.
p1496|different|high|Walls and Wells are different surnames.
p1497|same|medium|Association and its PAC.
p1498|same|high|Association and its PAC.
p1499|same|medium|Forest vs Forestry in the same PAC name.
p1500|same|high|Ltd vs Limited.
p1501|same|high|Car is a typo of Care.
p1502|same|high|Distinctive name.
p1503|same|high|Association and its PAC.
p1504|different|low|Fairly common name.
p1505|same|high|Abbreviations only.
p1506|same|low|Fairly uncommon surname Shepley.
p1507|same|high|Abbreviations and hyphen only.
p1508|same|medium|Association and its PAC.
p1509|same|high|Punctuation and PAC spelled out.
p1510|same|high|Distinctive name.
p1511|same|high|Abbreviations and typo only.
p1512|same|high|Association and its PAC.
p1513|same|high|Middle initial only.
p1514|different|medium|Common name, likely two people.
p1515|same|medium|Distinctive name.
p1516|same|low|Fairly uncommon name.
p1517|same|medium|Association and its PAC.
p1518|same|medium|Same business name entered as person and organisation.
p1519|same|high|Company and its political contributions account.
p1520|unsure|low|Same processor name but one entry is on behalf of FedEx.
p1521|same|high|Association and its PAC; abbreviations.
p1522|same|low|Fairly uncommon name.
p1523|same|high|Typo and abbreviations.
p1524|same|medium|Distinctive name; one adds a middle initial.
p1525|same|high|Association and its PAC account.
p1526|different|low|Fairly common name.
p1527|same|high|Conner is a typo of Connor.
p1528|same|medium|Union and its committee.
p1529|same|medium|Distinctive name.
p1530|unsure|low|A Virginia entity vs the LLC may be different companies in the family.
p1531|same|high|Prod is short for Production.
p1532|same|high|Acronym in brackets added.
p1533|different|high|Very common name.
p1534|different|low|Fairly common name.
p1535|same|high|Association and its PAC; abbreviations.
p1536|different|high|Price and Prince are different surnames.
p1537|different|high|Different trades (asphalt vs hospital).
p1538|same|high|Assn abbreviation only.
p1539|unsure|low|Pharmacists vs Pharmacy Association may or may not be the same group.
p1540|same|high|Car is a typo of Care.
p1541|same|high|Association and its PAC.
p1542|same|medium|Carpenters group and its PEC.
p1543|different|high|An association vs a business.
p1544|unsure|low|Development vs Developers may be different PACs.
p1545|different|high|Perdue and Pere are different surnames.
p1546|same|high|Company and its PAC.
p1547|same|high|Distinctive name.
p1548|same|low|Fairly uncommon name.
p1549|same|high|Parent company in brackets.
p1550|different|low|Fairly common name.
p1551|different|high|Walls and Wells are different surnames.
p1552|same|medium|Same Verizon political committee, different labels.
p1553|different|low|Fairly common name.
p1554|different|medium|Common name, likely two people.
p1555|same|low|Fairly uncommon name.
p1556|same|high|Incorporated vs Inc.
p1557|same|high|Distinctive name.
p1558|same|medium|Distinctive name.
p1559|same|high|Abbreviations and acronym only.
p1560|different|medium|Common name, likely two people.
p1561|different|high|Very common name.
p1562|same|high|Technologies vs Technology, punctuation.
p1563|different|high|A local union vs the international union.
p1564|different|high|Very common name.
p1565|same|high|Association fund and PAC.
p1566|same|medium|Distinctive name.
p1567|same|high|Firm and its own PAC.
p1568|unsure|low|Uncommon first name with common surname.
p1569|same|high|Punctuation only.
p1570|same|medium|Plain typo of a distinctive surname.
p1571|same|high|Typo in Telecommunications.
p1572|same|high|Abbreviations only.
p1573|same|medium|Fairly distinctive name.
p1574|different|medium|Common name, likely two people.
p1575|same|high|Typo in Association.
p1576|same|high|Physician vs Physicians.
p1577|unsure|low|Fairly common name; one adds a middle name.
p1578|different|high|Very common name.
p1579|same|high|Typos only.
p1580|same|high|Same union PAC.
p1581|same|high|DBA name added.
p1582|different|high|Different groups (Virginia Free vs forest PAC).
p1583|same|high|Same CWA COPE committee.
p1584|same|high|Plural and acronym only.
p1585|same|high|Typo in Association.
p1586|same|high|Typo and acronym only.
p1587|same|high|Plural and acronym only.
p1588|different|medium|Carlin and Caplin are both real surnames.
p1589|different|high|Different trades (wine vs beer wholesalers).
p1590|different|medium|Common name, likely two people.
p1591|same|medium|Same association PAC; Rx as short for Pharmacist.
p1592|different|high|Different trades (wine vs beer wholesalers).
p1593|unsure|low|Unspecified national name vs the Virginia chapter PAC.
p1594|same|medium|Distinctive name.
p1595|same|high|Acronym in brackets added.
p1596|different|low|Fairly common name.
p1597|different|medium|Berry and Beury are both real surnames.
p1598|same|medium|Same association PAC with State added.
p1599|unsure|low|Moderately common name.
p1600|same|high|Association and its PAC.
p1601|same|medium|Distinctive name with same middle initial.
p1602|different|medium|Mortgage lenders vs mortgage bankers.
p1603|same|medium|Abbreviated form of the same union name.
p1604|same|high|VA abbreviation only.
p1605|same|high|Plan added to the same company name.
p1606|same|high|Abbreviations only.
p1607|same|medium|Distinctive name.
p1608|same|high|Company and its employee PAC.
p1609|same|high|Same company entered as person and organisation.
p1610|same|medium|Distinctive name."""
rows=[l.split('|') for l in J.splitlines()]
with open('/home/user/TrackVA/data/money/pair_rater/work/batch_07.csv',newline='') as f:
    ids=[r['row'] for r in csv.DictReader(f)]
got=[r[0] for r in rows]
assert sorted(got)==sorted(ids) and len(set(got))==len(got), set(ids)^set(got)
for r in rows:
    assert len(r)==4 and r[1] in('same','different','unsure') and r[2] in('high','medium','low') and r[3].strip()
with open('/home/user/TrackVA/data/money/pair_rater/rater/batch_07.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['row','suggestion','confidence','reason']); w.writerows(rows)
from collections import Counter; print(len(rows),Counter(r[1] for r in rows))
