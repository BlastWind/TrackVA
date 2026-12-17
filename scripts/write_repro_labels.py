"""Writes the blind reproductive-health labels. Every judgement below was made by reading each bill; no keyword rules."""
import csv
from pathlib import Path

W = Path(__file__).resolve().parent.parent
SRC = W / "data/partB/blind/reproductive_health_bills.csv"
OUT = W / "data/partB/labels/reproductive_health_labels.csv"

U = "It does not address the legality, regulation, funding, coverage or protection of abortion or contraception, so it is unrelated"
M = "Maternal, prenatal, postpartum and infant care is outside the scope note and the bill does not change access to or protections for abortion or contraception, so it is unrelated"
F = "Fertility treatment and surrogacy are outside the scope note and the bill does not change access to or protections for abortion or contraception, so it is unrelated"
CURR = "It sets school curriculum content and does not change the legality, funding, coverage or protection of abortion or contraception, so it is unrelated"
A_EXT = "That adds a legal protection for patients, providers or those who assist them, which works against a proposition to limit such protections, so it is anti"
A_SHIELD = "That creates several legal protections for patients, providers and helpers, which works against a proposition to limit such protections, so it is anti"
A_AMEND = "That would establish constitutional protection for abortion and other reproductive decisions, the opposite of limiting such protections, so it is anti"
A_CONTRA_RIGHT = "That establishes a legal protection for contraception, which works against a proposition to limit such protections, so it is anti"
A_CONTRA_COV = "That expands insurance coverage of contraception, which works against a proposition to limit access, so it is anti"
A_DATA = "That shields a category of reproductive health information from law-enforcement seizure and so adds a privacy protection the proposition would limit, which makes it anti"
P_BORN = "That adds duties and criminal and disciplinary liability specific to abortion providers and so conditions the provision of abortion, which makes it pro"
STUDY = "A study resolution changes no law on abortion or contraception access or protections even though its subject is the amendment, so it is labelled unrelated"

u, a, p = "unrelated", "anti", "pro"

# (row numbers, label, what the bill does, why)
G = [
    ([1], u, "Directs the Medicaid agency to add neurobehavioral and neurorehabilitation facilities and seek a waiver for brain injury services", U),
    ([3], u, "Directs the Medicaid agency to implement a neurobehavioral science unit and seek a waiver for traumatic brain injury services", U),
    ([2, 259, 274], u, "Requires verifiable parental consent before a child's personal data is collected and bars processing it for targeted advertising, sale or profiling", U),
    ([188], u, "Requires verifiable parental consent before a child's personal data is collected and extends the definition of child to anyone under 18", U),
    ([4, 100], a, "Bars the Governor from recognizing extradition demands for out-of-state charges involving receipt of or assistance with reproductive health care services in Virginia that would not be crimes under Virginia law", A_EXT),
    ([36], a, "Bars the Governor from recognizing extradition demands for out-of-state charges involving receipt, provision of or assistance with reproductive health care services in Virginia that would not be crimes under Virginia law", A_EXT),
    ([5, 117, 139, 206], u, "Moves licensing of advanced practice registered nurses and licensed certified midwives from joint Board of Medicine and Board of Nursing oversight to the Board of Nursing alone", U),
    ([6, 121], u, "Directs school boards to consider policies letting students attend telehealth appointments on school property with parental consent", U),
    ([7, 159], u, "Requires Medicaid and private health plans to cover fertility preservation for cancer patients whose treatment risks infertility", F),
    ([129, 151, 194], u, "Requires Medicaid to cover fertility preservation for cancer patients and makes it a felony for a provider to use the provider's own gamete in assisted conception without consent", F),
    ([8], u, "Directs the Department of Health to let certified nurse midwives, licensed certified midwives and pediatric nurse practitioners serve on the nursery on-call roster", M),
    ([9, 51, 156], u, "Bars public schools from joining interscholastic organizations that exclude eligible home-instructed students from participation", U),
    ([101], u, "Bars public schools from joining interscholastic organizations that exclude eligible home-instructed students and requires school boards to open intramural programs to them", U),
    ([10], u, "Directs the Secretary of Health and Human Resources to review hospitals' informed consent procedures for surgeries every five years and report", U),
    ([11], u, "Requires judicial officers to consider pregnancy or recent birth and nursing when deciding bail and sets placement rules for nursing mothers who are held", M),
    ([12, 131], u, "Requires Medicaid and private health plans to cover diagnosis and treatment of the pediatric neuropsychiatric disorders PANDAS and PANS", U),
    ([13], a, "Provides that the criminal penalties for performing an abortion do not apply to terminating a nonviable pregnancy when failing to do so would likely cause the woman's death or substantial and irremediable physical harm", "That narrows criminal liability for providers who terminate such pregnancies and so adds a legal protection, which works against the proposition, so it is anti"),
    ([14, 115], u, "Directs the Medicaid agency to lift the bar on providing crisis stabilization services for nonhospitalized individuals in institutions for mental disease", U),
    ([15], u, "Broadens the legal definition of the practice of acupuncture and requires health plans to cover acupuncture treatments", U),
    ([16, 224], u, "Requires school and college athletic teams to be designated by biological sex and bars students whose biological sex is male from teams designated for females", U),
    ([17], u, "Requires licensure of donor human milk banks and requires private plans and Medicaid to cover pasteurized donor human milk for certain infants", M),
    ([252], u, "Requires licensure of donor human milk banks with a felony for unlicensed operation and requires private plans and Medicaid to cover pasteurized donor human milk for certain infants", M),
    ([18], u, "Requires Board of Medicine licensees who have contact with persons who are or may become pregnant to complete continuing education on implicit bias and cultural competency", U),
    ([29, 135], u, "Directs the Board of Medicine to require unconscious bias and cultural competency training for license renewal and to report completion numbers", U),
    ([141, 240], u, "Directs the Board of Medicine and the Board of Nursing to require unconscious bias and cultural competency training for license renewal and to report on it", U),
    ([19, 120], u, "Bars health carriers from imposing cost sharing for diagnosis and treatment of autism spectrum disorder for individuals aged 18 or younger", U),
    ([20], p, "Makes it a Class 4 misdemeanor to perform an abortion at any point after conception unless a physician finds it necessary to save the woman's life", "That prohibits nearly all abortions and so restricts the legality of the service in the direction the proposition states, so it is pro"),
    ([21, 77], u, "Clarifies timelines for dual-filed discrimination complaints under the Virginia Human Rights Act and lets either party request a notice of the right to sue", U),
    ([22], u, "Directs the Bureau of Insurance to study health plan step therapy protocols and report", U),
    ([23, 86], u, "Directs the Department of Health to give food banks information on helping people complete WIC applications", U),
    ([24], u, "Amends the Chesapeake Bay Preservation Act on reasonable land use and on which local bodies may grant Resource Protection Area exceptions", U),
    ([25], a, "Makes obtaining, disclosing, selling or disseminating personally identifiable reproductive or sexual health information without consumer consent a prohibited practice under the Virginia Consumer Protection Act", "That strengthens the privacy of reproductive health information, a protection the proposition would limit, so it is anti"),
    ([26, 140, 161], p, "Requires providers who attempt to terminate a pregnancy to give life-preserving care and hospital transfer to an infant born alive, with a Class 4 felony and licensing discipline for noncompliance and mandatory hospital reporting protocols", P_BORN),
    ([27], u, "Bars investor-owned electric utilities from recovering the costs of certain listed activities through base rates and requires annual reporting", U),
    ([28, 109, 278], a, "Prohibits issuing search warrants for menstrual health data stored on computers or other electronic devices", A_DATA),
    ([30], a, "Makes it a misdemeanor to obstruct entry to or exit from a health care facility or to approach a person within eight feet near a facility entrance to protest, counsel or hand out material without consent", "That protects physical access to health care facilities, which under the scope note includes facilities providing these services, and so works against the proposition, making it anti"),
    ([31], u, "Creates a refundable income tax credit of $2,000 per eligible birth for married individuals and per stillbirth", M),
    ([32, 256], u, "Bars denial of a marriage license on the basis of the sex, gender or race of the parties and requires recognition of such marriages", U),
    ([65, 238], u, "Proposes a constitutional amendment repealing the definition of marriage as one man and one woman and barring denial of marriage licenses on the basis of sex, gender or race", U),
    ([33], u, "Requires health carriers to cover diagnostic and supplemental breast examinations for high-risk individuals without cost sharing", U),
    ([34, 44, 46, 269], a, "Proposes a constitutional amendment establishing a fundamental right to reproductive freedom that the Commonwealth may not burden without a compelling state interest and that bars penalizing people who exercise or assist the right", A_AMEND),
    ([272], a, "Proposes a constitutional amendment establishing a fundamental right to reproductive freedom and barring penalties for exercising or assisting it, while allowing regulation of third-trimester abortion except where medically indicated or the fetus is not viable", "Its effects are mixed because it permits some third-trimester regulation, but its predominant effect is to establish constitutional protection for these services, so it is anti"),
    ([35], u, "Creates a registration, regulation and tax scheme for skill game machines", U),
    ([37, 69, 122], u, "Establishes a Fetal and Infant Mortality Review Team to analyze fetal and infant deaths and publish statistical data", M),
    ([38, 111], a, "Declares a state policy protecting abortion and gender-affirming care, bars Virginia law enforcement from assisting investigations of lawful care or menstrual health data, creates civil remedies against abusive out-of-state litigation and limits extradition and out-of-state subpoenas", A_SHIELD),
    ([61], a, "Declares a state policy protecting reproductive and gender-affirming care, bars Virginia law enforcement from assisting investigations of lawful care, creates civil remedies against abusive out-of-state litigation and limits extradition and out-of-state subpoenas", A_SHIELD),
    ([45], a, "Bars Virginia law enforcement from assisting investigations of lawful reproductive health care or menstrual health data, lets providers recover costs from frivolous suits and bars Board of Medicine discipline for abortion care that is lawful in Virginia", A_SHIELD),
    ([39, 203], u, "Directs the Medicaid agency to cover services of certified community health workers and convene a work group to design the benefit", U),
    ([87], u, "Directs the Medicaid agency to convene a work group on reimbursing certified community health workers and report", U),
    ([40], u, "Extends membership in the Virginia Law Officers' Retirement System to conservation officers", U),
    ([41], u, "Lets school boards adopt policies for stocking and administering undesignated glucagon in public schools", U),
    ([42], u, "Directs the Department of Corrections to give the Maternal Mortality Review Team access to medical records of formerly incarcerated decedents", M),
    ([43], u, "Requires facilities providing labor and childbirth services to adopt policies on doulas, newborn bonding, informed consent and patient transfers", M),
    ([47], u, "Is described only by its caption, which concerns standardized protocols for obstetric emergencies at hospitals, freestanding emergency departments and birthing centers", M),
    ([95, 218], u, "Requires hospitals, freestanding emergency departments and birthing centers to adopt standardized protocols for obstetric emergencies and take part in related training and data sharing", M),
    ([48, 108], u, "Directs the Medicaid agency to seek federal authority for presumptive Medicaid eligibility for pregnant individuals determined by qualified entities", M),
    ([49], u, "Lets school boards partner with private colleges on industry and trade dual-enrollment and training programs", U),
    ([50, 55], u, "Requires health plans to cover at-home blood pressure monitors without copayment for certain individuals", U),
    ([52], u, "Requires health plans to cover treatment of polycystic ovary syndrome diagnosed by a licensed provider", "The summary describes coverage for treating a medical condition and not coverage of or access to contraception or abortion, so it is unrelated"),
    ([53, 150], u, "Directs the Medicaid agency to convene a work group on reimbursement rates for the early intervention program for infants and toddlers with disabilities", U),
    ([54, 73, 178], u, "Directs Medicaid to cover violence prevention services for people injured by community violence and convenes a work group on the benefit", U),
    ([56], u, "Expands the definition of real estate broker to cover people who repeatedly deal in real estate contracts for compensation", U),
    ([57], p, "Bars state agencies from contracting with or granting public funds to any entity or affiliate that provides abortion services and repeals state funding of abortions for Medicaid-eligible women in cases of rape, incest or gross fetal anomaly", "That defunds abortion providers and removes public funding for certain abortions, which the scope note treats as limiting these services, so it is pro"),
    ([58], u, "Directs state agencies to set up mental health consultation, training, parent education and home visiting programs for children aged five or younger", U),
    ([59, 157], u, "Directs that the state Medicaid plan pay for essential hygiene products", U),
    ([60, 110], u, "Requires physicians to obtain informed consent with specified disclosures before a hysterectomy or oophorectomy except in life-threatening emergencies", "It regulates consent for surgical procedures that are not abortion or contraception services under the scope note, so it is unrelated"),
    ([62, 185, 202, 237], a, "Establishes a statutory right to obtain contraceptives and engage in contraception and creates a cause of action against anyone who infringes it", A_CONTRA_RIGHT),
    ([176], a, "Is described only by its caption, which concerns a right to access contraception", "A right to access contraception would establish a protection the proposition would limit, so on the limited text available it is anti"),
    ([63, 134], u, "Directs the Department of Health to contract for a mobile application for prenatal, pregnant and postpartum Medicaid-eligible individuals", M),
    ([105], u, "Directs the Department of Health to contract for a pregnancy mobile application and creates a remote monitoring pilot for maternal hypertension and diabetes", M),
    ([75], u, "Directs the Department of Health to run a pilot program of remote patient monitoring for maternal hypertension and maternal diabetes", M),
    ([64], u, "Prohibits charging compensation for assisting with veterans' benefits matters except as federal law permits", U),
    ([66, 143], u, "Lets licensed certified midwives practice without a practice agreement after 1,000 hours and allows midwives on hospitals' organized medical staff", M),
    ([67], u, "Lets physician assistants employed by hospitals and certain other facilities practice without a separate practice agreement", U),
    ([68], u, "Raises the equipment fee paid by emissions inspection stations and allows a credit card interchange fee", U),
    ([70, 146], u, "Requires health plans to cover therapeutic day treatment services for children with serious emotional disturbances", U),
    ([71, 142], u, "Requires health plans that cover obstetrical services to cover doula care by state-certified doulas", M),
    ([72, 261], u, "Adds citizenship or immigration status to the classes protected under the Virginia Human Rights Act", U),
    ([74], u, "Bars health plans from limiting the number of outpatient physical therapy visits for insureds with chronic disease", U),
    ([76, 226], u, "Requires student support agencies serving public schools to register and meet student data security and consent requirements", U),
    ([78, 93], u, "Requires social media platforms to obtain verifiable parental consent before a minor creates and uses an account", U),
    ([138, 181, 204, 248], u, "Bars social media platforms from using an addictive feed for users known to be under 18 without verifiable parental consent", U),
    ([79], u, "Requires health coverage for mental health and substance use disorder benefits using specified standards of care for medical necessity decisions", U),
    ([80, 116], u, "Requires health and family life education to include an ultrasound video and an animation showing human development inside the uterus", CURR),
    ([85], u, "Requires family life education guidelines on human reproduction to include viewing ultrasound videos of a fetus at three gestational stages", CURR),
    ([81, 193], u, "Requires health plans to offer coverage for infertility diagnosis and treatment, including in vitro fertilization, and directs a commission to consider it for the benchmark plan", F),
    ([82, 144], a, "Requires health plans with outpatient prescription drug coverage to cover prescribed and over-the-counter contraceptive drugs and devices, generally without cost sharing", A_CONTRA_COV),
    ([123], a, "Requires health plans with outpatient prescription drug coverage to cover any contraceptive drug or device available with or without a prescription, generally without cost sharing", A_CONTRA_COV),
    ([136, 267], a, "Requires health plans with outpatient prescription drug coverage to cover contraceptive drugs and devices, including over-the-counter ones, generally without cost sharing", A_CONTRA_COV),
    ([83, 183], u, "Directs the Speaker of the House of Delegates to order a study of the legal effects of a constitutional amendment on reproductive freedom, listing specific possible consequences to examine", STUDY),
    ([84, 190], u, "Establishes a framework for a retail marijuana market administered by the Virginia Cannabis Control Authority", U),
    ([88], u, "Directs the Medicaid agency to allow reimbursement for remote ultrasound procedures and remote fetal non-stress tests", M),
    ([89], p, "Establishes a right for health care professionals to decline to participate in any medical procedure or service that violates their conscience, with whistleblower protections and a private right of action", "The summary names no specific service, but a general refusal right extends to abortion and contraception and so conditions their provision, which on balance makes it pro"),
    ([223, 249], p, "Establishes a right for medical practitioners, health care institutions and payers to decline to participate in or pay for any procedure or service that violates their conscience, with a private right of action", "The summary names no specific service, but a general right to refuse to provide or pay extends to abortion and contraception and so conditions their provision and coverage, which on balance makes it pro"),
    ([90], u, "Establishes a Home Visiting Program in the Department of Social Services for pregnant people and parents of young children", M),
    ([91, 160], u, "Directs the Department of Health to convene a work group on a career fatigue and wellness program for emergency medical services personnel", U),
    ([92, 102], u, "Provides that school policies on parental notification of sexually explicit instructional material shall not be construed to permit censoring books", U),
    ([94], u, "Provides that abortion laws shall not be construed to limit in vitro fertilization or other assisted conception and requires genetic parents to contract on the disposition of embryos", "It concerns fertility treatment, which the scope note places out of scope, and does not change access to or protections for abortion or contraception, so it is unrelated"),
    ([96], u, "Waives sovereign immunity under the Virginia Human Rights Act and expands its definition of employer", U),
    ([214], u, "Lowers from 15 to five the employee threshold in the Virginia Human Rights Act's definition of employer", U),
    ([97], u, "Requires health insurers to cover and equally reimburse services lawfully performed by licensed certified midwives and licensed professional midwives", M),
    ([98], u, "Directs the Medicaid agency to remove or lower asset limits for Medicaid eligibility", U),
    ([99], u, "Replaces most of the Health Care Decisions Act with the Uniform Health Care Decisions Act on advance directives, capacity and surrogates", U),
    ([103, 254], u, "Specifies that a parent's right to access a minor child's academic or health records includes access through a secure website", "It is a general records-access rule that does not specifically address reproductive health information or services, so it is unrelated"),
    ([104], u, "Raises the mandatory minimum sentence for a second or subsequent use of a firearm in certain felonies from five to 10 years", U),
    ([106], u, "Allows an income tax deduction for in vitro fertilization expenses for taxable years 2025 through 2029", F),
    ([107], u, "Expands employee civil remedies for minimum wage and overtime violations and extends filing periods for certain employment claims", U),
    ([112, 179], u, "Establishes an Office of Community Schools in the Department of Education with planning grants and a coordinator program", U),
    ([113], u, "Directs the Department of Health to obtain all available federal funding for services for expecting mothers and fathers", M),
    ([114], u, "Bars in-person appearance requirements for SNAP and WIC applicants and codifies the WIC program", U),
    ([118, 191], u, "Prohibits state agencies and localities from using programs that convey or deny a benefit based solely on race, sex or ethnicity", U),
    ([119, 175], u, "Creates a program and fund, financed by a pet food surcharge, to reimburse veterinarians for sterilizing eligible cats and dogs", "It concerns veterinary sterilization of animals and not human reproductive health care, so it is unrelated"),
    ([124, 189, 211, 231, 277], u, "Directs the State Health Commissioner to reestablish the Task Force on Maternal Health Data and Quality Measures and report annually", M),
    ([125], u, "Designates a bridge in Smyth County as the Deputy Hunter D Reedy Memorial Bridge", U),
    ([126, 173], u, "Designates April 11 through 17 each year as Black Maternal Health Week in Virginia", M),
    ([127], u, "Directs the Medicaid agency to extend provider-to-provider consultation coverage to patient-initiated consultations, including by telemedicine", U),
    ([128], u, "Creates a nonrefundable income tax credit for private employers' costs during an employee's organ donation leave", U),
    ([130], u, "Requires instruction on menstrual education in grades four through eight under Board of Education standards", CURR),
    ([132, 264], u, "Requires insurers covering diabetes to include insulin, continuous glucose monitoring, foot and eye exams and self-management training without cost sharing", U),
    ([133], u, "Raises from 70 to 73 the age at which a person may be exempted from jury service on request", U),
    ([137], u, "Creates a Maternal Health Coordinator Program with a coordinator in each health district for outreach, case management and home visitation", M),
    ([145], u, "Bars large health care facilities and medical debt buyers from charging interest or late fees on medical debt and requires payment plans", U),
    ([147], u, "Creates a hearing process for modifying sentences of people convicted of certain marijuana felonies committed before July 2021", U),
    ([148], u, "Revises how Standards of Learning assessments are developed, administered, retaken and scored", U),
    ([149], u, "Bars a host city from holding another casino referendum for three years after one fails", U),
    ([152], u, "Revises requirements for diabetes medical management plans, student self-care and staff training in public schools", U),
    ([153], p, "Bars physicians and advanced practice registered nurses from performing an abortion without first confirming and documenting that it is not sought because of the sex or ethnicity of the unborn child, with license suspension or revocation and civil penalties", "That adds a precondition and provider penalties to abortion and so conditions and restricts its provision, which makes it pro"),
    ([154], u, "Makes certain fatal drug distributions felony homicide, adds mandatory fines for fentanyl and heroin offenses and creates an enforcement task force", U),
    ([155], u, "Replaces sell-by dates on food labels with standardized quality and safety date phrases", U),
    ([158], u, "Expands the Medicaid definition of telemedicine services to include real-time audio-only communication for patients at home", U),
    ([162, 233], u, "Lets unaccompanied homeless minors aged 14 or older consent to medical and surgical care as adults, expressly excluding sexual sterilization and abortion", "It leaves the existing rules for minors' abortion consent unchanged and does not otherwise alter access to abortion or contraception, so it is unrelated"),
    ([163], u, "Requires physicians to notify patients and obtain informed consent before students or trainees observe a procedure", U),
    ([164, 215], u, "Limits parental access to a minor's health records where access would likely deter the minor from seeking care and lets mature minors aged 16 or older consent to mental health treatment", "Its operative provisions concern mental health treatment and general records access rather than reproductive health services, so it is unrelated"),
    ([165], u, "Requires health insurers to cover colorectal cancer screening under American Cancer Society guidelines without cost sharing", U),
    ([166], u, "Extends to local and regional jails the limits on restraining prisoners who are pregnant or in postpartum recovery and adds officer training", M),
    ([167], u, "Allows up to 30 days of incarceration for a first technical probation violation and up to 90 days for a second", U),
    ([168], u, "Directs Medicaid to cover adult hearing screenings, audiological examinations and hearing aids", U),
    ([169], u, "Requires the Virginia Health Benefit Exchange to offer a special enrollment period for pregnant individuals", M),
    ([170], u, "Expands local authority to lower speed limits below 25 miles per hour to include state highways in business and residence districts", U),
    ([171, 232], u, "Adds flexibility and an exemption to Medicaid long-term services and supports screening for hospital patients discharged to skilled nursing care", U),
    ([172], u, "Directs the State Board of Local and Regional Jails to convene a work group on standards for pregnant and postpartum incarcerated persons", M),
    ([174, 228], u, "Directs Medicaid to cover rapid whole genome sequencing for young children receiving intensive care", U),
    ([177], u, "Lets a birth parent identify a caregiver for an alternative living arrangement for a child as a diversion from foster care", U),
    ([180], u, "Directs Medicaid to pay for care at certain recovery residences for substance use disorder and convenes a work group", U),
    ([182], u, "Directs state agencies to convene a work group on prioritizing substance abuse treatment for incarcerated pregnant women", M),
    ([184], u, "Directs the Department of Taxation to establish a registry of short-term rental properties with a civil penalty for unlawful listings", U),
    ([186, 266], u, "Expands Medicaid payment for remote patient monitoring to all pregnant and postpartum persons rather than only high-risk pregnancies", M),
    ([187], u, "Directs the Department of Health to evaluate disorders on the federal Recommended Uniform Screening Panel for inclusion in newborn screening", M),
    ([192], u, "Requires electronic filing and revises claim procedures under the Virginia Birth-Related Neurological Injury Compensation Program", M),
    ([195], u, "Directs the state to implement the federal extension option so children aged four or younger can receive early intervention services", U),
    ([196], u, "Commends the 100th Infantry Division", U),
    ([197], u, "Amends and adds items to the state budget enacted in 2024", "The summary identifies no provision on abortion or contraception funding or access, so on the text available it is unrelated"),
    ([198, 201], u, "Directs the Medicaid agency to cover postpartum doula care and report annually", M),
    ([199], u, "Requires providers leaving a carrier's panel to continue care for enrollees for set periods, including through the postpartum period for pregnant enrollees", U),
    ([200, 220], u, "Updates mandated coverage requirements for prostate cancer screening", U),
    ([205], a, "Bars the Board of Medicine from disciplining a doctor for abortion care that is lawful in Virginia wherever it was provided, and limits abortion-based licensing grounds to abortions prohibited by Virginia law", "That adds professional-discipline protection for abortion providers, which works against a proposition to limit such protections, so it is anti"),
    ([207], u, "Repeals the prohibition on accepting compensation for arranging surrogacy contracts", F),
    ([208, 268], u, "Establishes a permanent legislative Commission on Women's Health to study and make recommendations on women's and maternal health", "A study commission does not itself change access to or protections for abortion or contraception, so it is unrelated"),
    ([209], u, "Adjusts the definition of student bullying to list characteristics on which a power imbalance may be based", U),
    ([210, 222], u, "Directs a work group to plan expanding the Maternal Mortality Review Team's work to maternal morbidity data", M),
    ([212, 273], u, "Codifies the Mixed Delivery Grant Program and the Child Care Subsidy Program for early childhood care and education", U),
    ([213], u, "Restricts who may run voter registration activities at public high schools and requires parental consent for applicants under 18", U),
    ([216], u, "Allows terminally ill adults to request and providers to prescribe a self-administered drug to end the patient's life, with safeguards and penalties", U),
    ([217], u, "Exempts hospitals that solely provide maternity care from certificate of public need requirements", M),
    ([219], u, "Directs the Medicaid agency to cover comprehensive dental care for pregnant women and report annually", M),
    ([221], u, "Sets indoor air quality requirements for public school buildings and a complaint process for school employees", U),
    ([225], u, "Directs the Medicaid agency to review sickle cell disease medications, treatments and services annually and report", U),
    ([227, 241], u, "Makes permanent expired provisions on continuing unemployment benefits and waiving repayment of no-fault overpayments", U),
    ([229], u, "Requires pharmacy audit terms in contracts for self-funded employee welfare benefit plans", U),
    ([230], u, "Lets school boards adopt policies allowing volunteers to provide student life counseling and support services after school hours with parental consent", U),
    ([234], u, "Establishes a Women's Menstrual Health Program in the Department of Health to screen, treat and educate on menstrual disorders", "It addresses menstrual disorders and not abortion or contraception access or protections, so it is unrelated"),
    ([235], u, "Changes what audit information the Virginia Economic Development Partnership Authority includes in its annual operational plan report", U),
    ([236], u, "Requires health insurers to cover cancer follow-up testing without cost sharing and directs annual reporting", U),
    ([239], u, "Is described only by its caption, which concerns a Postpartum Depression Education Act and report", M),
    ([244], u, "Directs the Department of Health to run a public awareness campaign and resource hub on perinatal and postpartum depression", M),
    ([242], u, "Commends an organization named Ocean View Advocates for Reproductive Rights", "A commending resolution changes no law on abortion or contraception access or protections, so it is unrelated"),
    ([243], u, "Requires larger employers to give up to 10 days of unpaid bereavement leave, including for miscarriage, stillbirth and failed fertility procedures", "It is an employment-leave measure and does not change access to or protections for abortion or contraception, so it is unrelated"),
    ([245], a, "Limits extradition for out-of-state charges involving reproductive health care services lawful in Virginia and makes obtaining or disclosing reproductive or sexual health information without consent a prohibited consumer practice", A_SHIELD),
    ([246], u, "Makes families receiving Medicaid or WIC categorically eligible for the Child Care Subsidy Program", U),
    ([247], u, "Requires health plans to cover speech therapy as a treatment for stuttering without visit limits or utilization review", U),
    ([250], u, "Lets party-nominated candidates for local offices choose whether their party is shown on the ballot", U),
    ([251], u, "Repeals carbon emission and renewable energy development provisions for electric utilities and declares new nuclear planning in the public interest", U),
    ([253], u, "Lets community services boards convert unused Community Living waivers to other developmental disability waivers", U),
    ([255], u, "Authorizes all counties and cities to impose an additional local sales tax for school construction if approved by referendum", U),
    ([257], u, "Prohibits selling or disseminating items depicting an actual person that were created with artificial intelligence without disclosure", U),
    ([258], u, "Makes killing the fetus of another in the heat of passion or through grossly reckless conduct voluntary or involuntary manslaughter", "It addresses harm to a fetus caused by a third party and does not regulate the provision or receipt of abortion, so it is unrelated"),
    ([260], u, "Requires community services boards to hold quarterly stakeholder meetings and report on them annually", U),
    ([262], u, "Requires public colleges to post and distribute information on resources and rights for pregnant and parenting students", "It is an information requirement for colleges and does not change access to or protections for abortion or contraception, so it is unrelated"),
    ([263], u, "Dissolves the formulary and formulary committee for therapeutic pharmaceutical agents prescribed by optometrists", U),
    ([265, 279], u, "Creates a workers' compensation presumption that firefighters' infertility arose from their employment", F),
    ([270], u, "Extends the sunset of the tax credit for conservation tillage and precision agricultural equipment to 2030", U),
    ([271], u, "Grants compensation to a named individual for wrongful incarceration", U),
    ([275], u, "Lets a discrimination complainant sue after 180 days if no notice of the right to sue has been issued", U),
    ([276], u, "Bars health carriers from placing less favorable coverage limits on non-opioid pain drugs than on opioid pain drugs", U),
]

labels = {}
for nums, label, what, why in G:
    for n in nums:
        rid = f"R{n:03d}"
        assert rid not in labels, rid
        labels[rid] = (label, f"{what}. {why}.")

with SRC.open(newline="") as f:
    ids = [r["row_id"] for r in csv.DictReader(f)]

# self-check: full coverage, valid labels, exactly two sentences
assert len(ids) == len(set(ids)) and set(ids) == set(labels), set(ids) ^ set(labels)
for rid, (label, reason) in labels.items():
    assert label in (p, a, u), rid
    assert reason.count(".") == 2 and reason.count(". ") == 1, (rid, reason)

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row_id", "label", "reason"])
    for rid in ids:
        w.writerow([rid, *labels[rid]])

with OUT.open(newline="") as f:
    rows = list(csv.DictReader(f))
assert [r["row_id"] for r in rows] == ids
from collections import Counter
print(len(rows), len(ids), Counter(r["label"] for r in rows))
