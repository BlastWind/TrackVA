"""Writes the first-read judgments for batch_01 (each row judged by hand by the model rater)."""
import csv, sys
J = """p0001|unsure|low|In-between name: common first name with an uncommon surname.
p0002|same|high|Same association; one adds the acronym, the other abbreviates Association.
p0003|same|medium|The association and a PAC under the same police association name, likely its own PAC.
p0004|same|high|PAC versus Political Action Committee with acronym; same committee.
p0005|unsure|low|In-between name: common first name with a moderately uncommon surname.
p0006|same|medium|Distinctive name, likely one person giving from two addresses.
p0007|same|high|VA is an abbreviation of Virginia; same PAC.
p0008|unsure|low|In-between name: fairly common name, both carry II.
p0009|same|low|Fairly distinctive name in the United States.
p0010|same|medium|Distinctive name, likely one person.
p0011|same|medium|One name adds Association; same business owners group PAC.
p0012|same|high|Same coalition; typos and PAC added.
p0013|different|high|Different trade: wine wholesalers versus beer wholesalers.
p0014|same|medium|Distinctive name, likely one person.
p0015|same|medium|Distinctive name; one adds a middle initial.
p0016|same|low|Fairly distinctive name.
p0017|same|medium|Bank added to the same company name.
p0018|same|high|Same law office; one adds a middle initial and PLLC.
p0019|same|high|Same employee fund; abbreviations and punctuation differ.
p0020|same|medium|Same committee; one adds an account label.
p0021|same|medium|Distinctive name, likely one person.
p0022|different|medium|Common name, probably two people.
p0023|same|high|Assoc. is an abbreviation of Association; same PAC.
p0024|same|high|Employee versus Employees; same PAC.
p0025|same|high|Same wholesalers group; one adds Association (misspelled).
p0026|same|medium|Distinctive name, likely one person.
p0027|same|high|Pharmacist versus Pharmacists; same PAC.
p0028|same|medium|Same importer; abbreviation and Ltd differ.
p0029|same|high|Same company name entered once as an individual.
p0030|same|medium|Abbreviations and Associate versus Association; same apartment management group.
p0031|same|medium|Distinctive name, likely one person.
p0032|different|medium|Fick and Flick are both real surnames.
p0033|same|medium|Distinctive name; one adds a middle name.
p0034|same|high|VA is an abbreviation of Virginia; same group.
p0035|same|medium|AF (action fund) added to the same organisation name.
p0036|different|medium|Common name, probably two people.
p0037|different|high|Murray and Ray are different surnames.
p0038|same|medium|The pharmacists association and its own PAC.
p0039|same|medium|Fairly distinctive name; one adds a middle initial.
p0040|unsure|medium|Institute versus a Virginia PAC that may belong to a state chapter.
p0041|different|high|Different trade: apartment association versus optometric association.
p0042|unsure|low|In-between name: common first name with a less common surname.
p0043|same|high|Typo in Associations; same coalition.
p0044|different|medium|Common name, probably two people.
p0045|same|medium|The education association and its own PAC.
p0046|same|high|VA is an abbreviation of Virginia; PAC added.
p0047|unsure|low|In-between name; one adds a middle initial.
p0048|same|medium|Same beverage association PAC; registration numbers differ by one digit, likely a typo.
p0049|same|medium|One adds Assoc; same coal producers PAC.
p0050|same|medium|Distinctive name, likely one person.
p0051|same|medium|Distinctive hyphenated name, likely one person.
p0052|same|high|Va is an abbreviation of Virginia; same club.
p0053|same|high|One adds Assn; same trial lawyers group.
p0054|unsure|medium|One is the company's Virginia committee, the other may be its national committee.
p0055|same|high|Typo in Management and VA abbreviation; same PAC.
p0056|different|low|Fairly common name, probably two people.
p0057|same|medium|One name is a shortened form of the same SEIU committee.
p0058|same|high|One name drops Companies; same insurance association.
p0059|same|high|One adds AFL-CIO; same labour federation.
p0060|same|high|Typo and Associate versus Association; same PAC.
p0061|same|high|Same CORPAC committee with punctuation and PAC differences.
p0062|unsure|medium|State Farm PAC may or may not be the agents and employees PAC.
p0063|same|high|One adds USA Inc.; same company.
p0064|different|high|Different trade: land title versus maritime.
p0065|different|medium|Common name, probably two people.
p0066|same|high|Va abbreviation and PAC added; same accountants society.
p0067|different|medium|Shepperd and Sheppard are both real surname spellings.
p0068|same|low|Fairly distinctive name; one adds a middle name.
p0069|different|high|Common name, probably two people.
p0070|same|medium|One adds Contractors; same heavy construction PAC.
p0071|same|high|Abbreviations and PAC differ; same auto dealers association.
p0072|same|medium|Abbreviations and PAC differ; same auto dealers association.
p0073|same|high|Same Walmart PAC; capitalisation and labels differ.
p0074|different|medium|Common name, probably two people.
p0075|different|high|A regional district of the union versus the union itself.
p0076|same|high|One adds Association (misspelled); same propane gas PAC.
p0077|same|low|Fairly distinctive name.
p0078|same|high|Steelworkers versus Steel Workers; same district.
p0079|same|medium|One adds Improvement and a hyphen; same providers PAC.
p0080|same|medium|Same committee; one adds an account label.
p0081|different|medium|Common name, probably two people.
p0082|different|medium|Common name, probably two people.
p0083|same|high|One adds The and the sponsor; same committee.
p0084|same|high|Distributing versus Distribution Company; same distributor.
p0085|same|high|Abbreviations and a typo; same PAC.
p0086|same|medium|The gas company and its own PAC.
p0087|different|medium|Common name, probably two people.
p0088|different|medium|Meyers and Meyer are both real surnames, with a middle initial on one.
p0089|different|high|Different middle names, probably two people.
p0090|same|medium|One adds FEC; same PAC name.
p0091|same|low|Fairly distinctive name; one adds a middle initial.
p0092|different|medium|The national institute versus a Virginia PAC that is a state branch.
p0093|same|medium|VA abbreviation and a registration label; same PAC.
p0094|same|high|Ampersand only; same firm.
p0095|same|medium|The hospitality association and its own PAC.
p0096|same|high|The police association and its PAC account.
p0097|different|high|Howe and Howell are different surnames.
p0098|same|medium|The insurance association's PAC versus its political account.
p0099|same|medium|One name is a shortened form of the same candidate committee.
p0100|same|high|Assoc versus Association; same union.
p0101|different|medium|Common name, probably two people.
p0102|unsure|medium|The company versus its Virginia branch.
p0103|same|high|N. versus North and capitalisation; same company.
p0104|same|medium|The pharmacists association and its own PAC.
p0105|different|medium|Common name, probably two people.
p0106|same|high|Associate versus Association; same PAC.
p0107|unsure|low|In-between name.
p0108|same|high|Abbreviations only; same PAC.
p0109|different|medium|The Virginia chapter versus the national contractors group.
p0110|same|high|One spells out the union's full name.
p0111|same|high|Typos and PAC spelled out; same hospital association PAC.
p0112|same|medium|Distinctive name; one adds a middle initial.
p0113|same|high|One adds Beverage Company; same company.
p0114|different|high|The union versus its Local 689 PAC.
p0115|same|medium|Political Fund versus PAC for the same McKesson employees.
p0116|different|high|Common name, probably two people.
p0117|same|medium|One adds a custodial account label; same company.
p0118|different|medium|Greene and Green are both real surnames.
p0119|same|medium|PhRMA and its own committee.
p0120|different|low|Fairly common name, probably two people.
p0121|different|medium|Common name, probably two people.
p0122|same|medium|One adds trust date abbreviations; same family investment.
p0123|same|high|Holdings versus Holding; same PAC.
p0124|same|medium|Same committee; one adds an account label.
p0125|same|high|Distinctive name, likely one person.
p0126|different|medium|Trant and Trent are both real surnames.
p0127|unsure|low|In-between name.
p0128|same|high|Technology versus Technologies; same company.
p0129|unsure|low|In-between name; one adds a middle name.
p0130|unsure|low|In-between name; one adds a middle name.
p0131|same|high|One adds Assoc; same store owners PAC.
p0132|different|low|Common name, probably two people.
p0133|same|high|Co. versus Company and acronym; same insurer.
p0134|same|high|Same company political account; labels differ.
p0135|different|medium|Common name, probably two people.
p0136|same|high|Auto versus Automobile; same association.
p0137|different|high|Devine and Devlin are different surnames.
p0138|same|medium|One adds Television; same cable PAC.
p0139|same|medium|Distinctive name; one adds a middle initial.
p0140|same|medium|Shufflebarker looks like a typo of Shufflebarger.
p0141|same|high|One spells out the PAC's full name.
p0142|same|low|Fairly distinctive name.
p0143|unsure|low|In-between name.
p0144|same|high|Same committee name entered once as an individual.
p0145|same|high|VA is an abbreviation of Virginia; same PAC.
p0146|same|medium|The mutual insurance association and its own PAC.
p0147|different|high|Common name, probably two people.
p0148|different|medium|The trade versus its Local 10 PAC.
p0149|same|medium|One adds an account label; same association.
p0150|unsure|medium|The parent company versus a corporate services subsidiary.
p0151|same|high|Abbreviations and a hyphen; same association.
p0152|same|medium|Distinctive name with the same initial and suffix.
p0153|unsure|medium|National CAI PAC versus a Virginia PAC that may be a state chapter.
p0154|same|medium|The insurance association and its own PAC.
p0155|same|high|Assn versus Association; same PAC.
p0156|same|high|Same committee name entered once as an individual.
p0157|different|high|Independent automobile dealers is a narrower group.
p0158|different|high|Different middle initials and surname spellings, probably two people.
p0159|same|medium|Distinctive name, likely one person.
p0160|same|medium|One spells out PAC and adds of VA.
p0161|same|medium|Same candidate committee; one includes a middle name.
p0162|same|high|The loggers association and its PAC account.
p0163|same|high|MidAlantic looks like a typo of MidAtlantic.
p0164|same|high|Same CORPAC committee; wording differs.
p0165|same|medium|The company and its campaign contribution fund.
p0166|different|medium|Common name, probably two people.
p0167|same|high|Typos only; same Realtors PAC.
p0168|different|high|Common name, probably two people.
p0169|same|medium|Distinctive name, likely one person.
p0170|same|high|VA abbreviation and PAC added; same chapter.
p0171|unsure|low|In-between name; same middle initial and Jr on both.
p0172|same|high|One adds Ass. PAC; same contractors group.
p0173|same|high|Typo in Coalition and PAC added; same coalition.
p0174|different|high|The international union versus its Local 400 PAC.
p0175|same|medium|The providers association and its own PAC.
p0176|same|medium|One name is a shortened form of the same union committee.
p0177|same|high|Typo in Association and PAC added; same group.
p0178|same|medium|Forest versus Forestry; likely the same products association.
p0179|same|medium|One adds Federal Account; same county committee.
p0180|same|low|One adds Virginia; likely the same PAC.
p0181|different|high|Common name, probably two people.
p0182|different|medium|Common name, probably two people.
p0183|unsure|medium|The casino brand versus its Portsmouth location.
p0184|same|medium|Same State Farm agents and employees PAC; wording differs.
p0185|same|medium|Distinctive name, likely one person.
p0186|same|low|Fairly distinctive name with the same initial and Jr on both.
p0187|unsure|low|In-between name.
p0188|unsure|medium|The Virginia club may differ from a national Verizon PAC.
p0189|same|high|Abbreviations only; same PAC.
p0190|same|high|Va is an abbreviation of Virginia; same society.
p0191|same|medium|Distinctive name; one adds middle names.
p0192|same|high|Typos and VA abbreviation; same chiropractic PAC.
p0193|same|high|Typo in Political; same account.
p0194|unsure|low|In-between name; one adds a middle initial.
p0195|same|high|Govt. abbreviation and LLC; same firm.
p0196|same|high|Assn abbreviation; same association.
p0197|same|high|Same firm name entered once as an individual; The added.
p0198|different|high|Robins and Robinson are different surnames.
p0199|different|high|Common name, probably two people.
p0200|different|low|Fairly common name, probably two people.
p0201|unsure|medium|One adds SEMCO Energy, a different company in the family.
p0202|unsure|medium|Highway may name a different PAC.
p0203|same|medium|The education association's fund versus its PAC.
p0204|different|high|Different trade: propane gas versus oil and gas.
p0205|unsure|low|In-between name.
p0206|same|high|Employee versus Employees; same fund.
p0207|same|low|Same middle initial and Jr on both; fairly common base name.
p0208|different|high|Common name, probably two people.
p0209|same|medium|Petusky looks like a typo of Patusky.
p0210|same|medium|The league and its own PAC.
p0211|same|high|Employee versus Employees; same PAC.
p0212|same|high|Abbreviations and a typo; same association.
p0213|same|medium|Distinctive name; one adds a middle initial.
p0214|different|medium|Beery and Berry are both real surnames.
p0215|same|medium|One adds State; same candidate committee.
p0216|same|high|Distinctive name, likely one person.
p0217|unsure|medium|Institute versus a Virginia PAC that may belong to a state chapter.
p0218|same|high|Abbreviations and acronym; same association.
p0219|different|high|The international union versus its Local 400 PAC.
p0220|same|high|Typo in Association and PAC added; same committee.
p0221|unsure|low|In-between name; one adds a middle initial.
p0222|same|medium|Same chapter; PAC versus AC label.
p0223|unsure|low|In-between name.
p0224|same|high|Distinctive name with the same middle initial.
p0225|same|medium|The company and its own employees PAC.
p0226|same|high|Abbreviations only; same PAC.
p0227|same|medium|National looks like a typo of Natural.
p0228|same|medium|One adds Union; same transportation union PAC.
p0229|unsure|medium|Education Association versus Educators Association may be different groups.
p0230|different|medium|Common name, probably two people."""
rows = [l.split("|", 3) for l in J.splitlines()]
with open(sys.argv[1], newline="") as f:
    batch = [r["row"] for r in csv.DictReader(f)]
ids = [r[0] for r in rows]
assert sorted(ids) == sorted(batch) and len(set(ids)) == len(ids), "row mismatch"
for r in rows:
    assert r[1] in {"same","different","unsure"} and r[2] in {"high","medium","low"} and r[3].strip()
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row","suggestion","confidence","reason"]); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r[1] for r in rows))
