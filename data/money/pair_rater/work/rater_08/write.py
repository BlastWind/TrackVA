import csv
D = """p1611|same|medium|Distinctive name with full middle name; probably one person.
p1612|same|high|Same LLC with a trade name (DBA) added.
p1613|different|medium|Common name; probably two people.
p1614|same|high|Same apartment management association; abbreviations and PAC added.
p1615|different|medium|Common name; probably two people.
p1616|same|medium|Same committee; one entry names its exempt functions account.
p1617|different|high|Taylor and Traylor are two real surnames.
p1618|same|high|Virginia abbreviated as VA.
p1619|same|high|Same association PAC with abbreviations and a truncated PAC.
p1620|different|medium|Common name; probably two people.
p1621|same|high|Same association PAC; abbreviations and Account added.
p1622|same|high|Differs only by an ampersand.
p1623|same|high|Differs only by a spelling slip.
p1624|unsure|low|Second name adds Virginia, which may be a state branch.
p1625|same|high|Same name entered once as an individual and once as a committee.
p1626|same|high|Differs only in word order of The and punctuation.
p1627|unsure|low|Name with a III suffix but one entry lacks the middle initial; moderately common.
p1628|same|high|Same association; punctuation and a typo differ.
p1629|same|medium|Distinctive surname; middle initial only on one entry.
p1630|unsure|low|Moderately common name; middle initial only on one entry.
p1631|same|high|Association and its own PAC with abbreviations.
p1632|same|high|Same contractors PAC; association name and acronym added.
p1633|same|medium|Distinctive surname with matching initials.
p1634|same|high|Association abbreviated as Ass.
p1635|same|high|Same international union; AFL-CIO affiliation added.
p1636|same|high|Same apartment management association; abbreviations differ.
p1637|same|high|Plainly a typo of the same distinctive surname.
p1638|same|medium|Looks like a typo of the same surname.
p1639|same|medium|Distinctive surname; middle initial only on one entry.
p1640|same|low|Fairly distinctive name; middle name only on one entry.
p1641|same|high|Same company employee PAC; Corp vs Group naming.
p1642|different|medium|Second is a state chapter of the club.
p1643|unsure|low|Bankers vs Lenders may be a different group or a renamed association.
p1644|same|medium|Same union; punctuation and Union added.
p1645|same|medium|Same organisation with Fund added.
p1646|different|medium|Common name; probably two people.
p1647|same|high|Same association and its PAC; abbreviations differ.
p1648|unsure|low|Moderately common name.
p1649|same|high|Differs only by a typo.
p1650|same|medium|Same towing business with and Recovery added.
p1651|same|high|Same PAC; acronym in brackets added.
p1652|same|high|Same candidate committee; office named in full.
p1653|different|low|Fairly common name; probably two people.
p1654|same|medium|Same committee; one entry names its exempt functions account.
p1655|same|medium|Fairly distinctive name.
p1656|same|high|Same company employee PAC; Corp vs Group naming.
p1657|same|high|Same account; punctuation and Account differ.
p1658|different|medium|Fees and Fee could be two real surnames.
p1659|same|medium|Second is a truncated name of the same network.
p1660|different|medium|Common name; probably two people.
p1661|same|medium|Same company employee fund; Good Government Fund vs PAC.
p1662|different|medium|Parent company vs a services company in the family.
p1663|same|medium|Same concrete association PAC; Mixed vs Mix and Assoc added.
p1664|different|medium|Common name; probably two people.
p1665|same|medium|Distinctive surname; middle initial only on one entry.
p1666|unsure|low|Moderately common name.
p1667|unsure|low|Short name of uncertain frequency.
p1668|unsure|low|Moderately common name; middle initial only on one entry.
p1669|same|medium|Same full name with middle initial and Jr.
p1670|different|medium|Common name; probably two people.
p1671|same|high|Virginia abbreviated as VA.
p1672|different|medium|Common name; probably two people.
p1673|same|medium|Distinctive name with matching middle initial.
p1674|same|medium|Looks like a typo of the same name.
p1675|different|medium|PAC vs a dealer services company of the association.
p1676|different|high|Johnston and Johnson are two real surnames.
p1677|different|medium|Common name; probably two people.
p1678|same|high|Same PAC; PAC truncated.
p1679|same|medium|Same company; US dropped from one entry.
p1680|same|high|Distinctive name; probably one person.
p1681|unsure|low|Moderately common name; middle initial only on one entry.
p1682|same|medium|Same institute PAC; VA added and plural differs.
p1683|same|high|Differs by punctuation and a typo.
p1684|same|high|Distinctive name; probably one person.
p1685|same|medium|Services vs States looks like a slip for the same insurer.
p1686|unsure|low|Education vs Educators may be a slip or a different association.
p1687|different|medium|Common name; probably two people.
p1688|same|high|Differs only by plural spelling.
p1689|different|medium|Common name; probably two people.
p1690|same|medium|Same company employee fund; Good Government Fund vs PAC.
p1691|different|medium|Common name; probably two people.
p1692|same|high|Same wholesalers association and its PAC.
p1693|same|medium|Same realtors association and its PAC.
p1694|same|medium|Fairly distinctive name.
p1695|same|medium|Distinctive surname.
p1696|same|high|Plainly a typo of the same hyphenated surname.
p1697|same|low|Same plasterers union name; Shop Hands and PAC added.
p1698|different|high|Hospitality and travel vs hospital and healthcare.
p1699|unsure|low|Moderately common name.
p1700|same|medium|Distinctive first name; middle initial only on one entry.
p1701|different|high|Very common name; probably two people.
p1702|different|low|Fairly common name; probably two people.
p1703|same|high|Same union with Union added.
p1704|different|medium|Common name; probably two people.
p1705|different|low|Fairly common name; probably two people.
p1706|same|medium|Distinctive name.
p1707|different|medium|Common name; probably two people.
p1708|same|high|Distinctive name; probably one person.
p1709|same|high|Plainly a typo of the candidate's surname.
p1710|unsure|low|Moderately common name.
p1711|same|high|Same PAC; Association dropped from one entry.
p1712|different|high|Cleary and Cary are two real surnames.
p1713|same|high|Virginia abbreviated as VA.
p1714|same|high|Same PAC; former name and registration number added.
p1715|same|medium|Same association and its PAC, truncated name.
p1716|same|high|Tech vs Technology abbreviation.
p1717|same|high|Differs only by a typo.
p1718|same|high|Same association; Association Inc added.
p1719|unsure|low|Apartment Association vs Apartment Management Association may be different groups.
p1720|same|medium|Distinctive name with matching middle initial.
p1721|same|medium|Distinctive surname.
p1722|different|high|Very common name; probably two people.
p1723|same|medium|Distinctive surname.
p1724|same|medium|Fairly distinctive surname.
p1725|same|high|Same institute and its PAC; plural differs.
p1726|same|high|Same institute PAC; acronym added.
p1727|same|high|Virginia abbreviated as VA.
p1728|unsure|low|Moderately common name.
p1729|different|medium|Common name; probably two people.
p1730|same|high|Differs by a typo and LLC.
p1731|same|medium|Distinctive name.
p1732|different|medium|Common name; probably two people.
p1733|same|high|Same wholesalers PAC with registration number added.
p1734|same|medium|Same institute and its Virginia PAC fund.
p1735|same|high|Same association PAC; abbreviations differ.
p1736|different|high|Gardiner and Gardner are two real surnames.
p1737|same|high|Same association; abbreviations and PAC differ.
p1738|different|low|Fairly common name; digits in one entry look like a data-entry slip.
p1739|different|high|Action Fund vs Victory Fund are separate committees.
p1740|different|low|Fairly common name; probably two people.
p1741|same|high|Same firm with P.C. added.
p1742|different|medium|Common name; probably two people.
p1743|different|medium|Common name; probably two people.
p1744|different|high|Very common name; probably two people.
p1745|same|high|Differs by typos and PAC.
p1746|different|medium|Common name; probably two people.
p1747|same|high|Legislative Education abbreviated.
p1748|different|medium|PAC vs a dealer services company of the association.
p1749|different|low|Fairly common name; probably two people.
p1750|same|low|First looks like a truncated name of the franchisee coalition.
p1751|same|high|Same PAC; acronym added.
p1752|same|high|Differs only by typos.
p1753|different|medium|Second is the state chapter of the club.
p1754|same|medium|Distinctive name.
p1755|unsure|low|Moderately common name; middle initial only on one entry.
p1756|different|low|Fairly common name; probably two people.
p1757|same|medium|Company and its own PAC.
p1758|same|high|Plainly a typo of the same hyphenated surname.
p1759|same|medium|Farm bureau and its own PAC.
p1760|unsure|low|Moderately common name.
p1761|same|high|Same association; abbreviations differ.
p1762|same|medium|Same institute PAC; VA added and plural differs.
p1763|same|high|Same company name entered twice.
p1764|unsure|low|Moderately common name.
p1765|different|medium|Common name; probably two people.
p1766|different|high|Williams and Williamson are two real surnames.
p1767|different|high|Wine wholesalers vs beer and wine wholesalers are different groups.
p1768|different|medium|Second is a state chapter of the association.
p1769|different|low|Fairly common name; probably two people.
p1770|different|high|Hendrickson and Hendrick are two real surnames.
p1771|same|medium|Full name with middle name matches; fairly distinctive.
p1772|same|medium|Full name with middle name matches; fairly distinctive.
p1773|different|low|Fairly common name; probably two people.
p1774|unsure|low|Moderately common name; middle name only on one entry.
p1775|same|high|Same committee; acronym in brackets added.
p1776|same|high|Association abbreviated as Assoc.
p1777|unsure|low|Uncommon first name with a very common surname.
p1778|same|high|Same association and its PAC; abbreviations differ.
p1779|same|medium|Distinctive name.
p1780|different|low|Fairly common name; probably two people.
p1781|same|medium|Cable association and its own PAC.
p1782|different|high|Wine wholesalers vs beer wholesalers are different trades.
p1783|same|high|Differs by a typo and abbreviation.
p1784|different|medium|Common name; probably two people.
p1785|same|high|Same PAC; Association dropped from one entry.
p1786|same|high|Same PAC; Association dropped from one entry.
p1787|same|high|Womens vs Women only.
p1788|unsure|low|Moderately common name; middle initial only on one entry.
p1789|same|medium|Virginia abbreviated and Limited added.
p1790|different|high|Very common name; probably two people.
p1791|same|high|Association and its political account; acronym and typo differ.
p1792|same|medium|Same PAC; of Virginia added.
p1793|same|medium|Company and its own employee PAC.
p1794|same|high|Same company with a trade name (DBA) added.
p1795|same|high|Differs only by plural spelling.
p1796|same|high|Same society and its PAC; abbreviation differs.
p1797|different|medium|Common name; probably two people.
p1798|same|high|Differs by spacing and abbreviation.
p1799|same|medium|Association and its own PAC.
p1800|different|medium|Common name; probably two people.
p1801|different|medium|Common name; probably two people.
p1802|different|high|Wine wholesalers vs beer wholesalers are different trades.
p1803|different|medium|Common name; probably two people.
p1804|same|high|Same employee fund; abbreviation and typo differ.
p1805|same|high|Same association and its PAC; spelling differs.
p1806|unsure|low|Moderately common name.
p1807|different|high|Apartment association vs maritime association.
p1808|different|low|Fairly common name; probably two people.
p1809|same|high|Plainly a typo of Portsmouth.
p1810|same|high|Same association and its PAC.
p1811|same|medium|Insurer and its own PAC.
p1812|different|medium|Common name; probably two people.
p1813|different|medium|Sansone and Sanzone are two real surnames.
p1814|same|high|Same firm; ampersand and P.C. differ.
p1815|same|high|Differs only by plural spelling.
p1816|unsure|low|Moderately common name.
p1817|different|low|Fairly common name; probably two people.
p1818|same|high|Distinctive name; probably one person.
p1819|same|high|Same association and PAC; abbreviations differ.
p1820|same|high|Distinctive full name with Jr on both.
p1821|same|high|Association and its own PAC.
p1822|same|medium|Anesthetists vs Anesthesiology looks like a renamed association.
p1823|same|medium|Distinctive surname; middle name only on one entry.
p1824|different|high|Oil and gas vs propane gas are different associations.
p1825|same|high|Association abbreviated as Assn.
p1826|same|medium|Same state police association PAC; Assoc dropped.
p1827|unsure|low|Moderately common name; middle initial only on one entry.
p1828|different|medium|Berry and Beery are two real surnames.
p1829|same|high|Same association; PAC acronym in brackets.
p1830|different|medium|Common name; probably two people.
p1831|different|low|Fairly common name; probably two people.
p1832|same|high|Distinctive name; probably one person.
p1833|same|high|Same PAC; plural and truncation differ.
p1834|same|medium|Differs only by plural; common business name.
p1835|different|medium|Common name; probably two people.
p1836|different|medium|Common name; probably two people."""
rows=[l.split('|') for l in D.splitlines()]
with open('/home/user/TrackVA/data/money/pair_rater/work/batch_08.csv',newline='') as f:
    ids=[r['row'] for r in csv.DictReader(f)]
got=[r[0] for r in rows]
assert sorted(got)==sorted(ids) and len(set(got))==len(got), set(ids)^set(got)
for r in rows:
    assert len(r)==4 and r[1] in('same','different','unsure') and r[2] in('high','medium','low') and r[3].strip()
with open('/home/user/TrackVA/data/money/pair_rater/rater/batch_08.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['row','suggestion','confidence','reason']); w.writerows(rows)
from collections import Counter; print(len(rows),Counter(r[1] for r in rows))
