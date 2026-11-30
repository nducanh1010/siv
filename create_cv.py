from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# --- Page margins ---
section = doc.sections[0]
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)

def set_font(run, name='Calibri', size=10, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(doc, text, size=12, bold=True, color=(0,0,0), space_before=8, space_after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold, color=color)
    return p

def add_hr(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)

def add_two_col(doc, left_text, right_text, left_bold=True, right_italic=True, size=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    run_left = p.add_run(left_text)
    set_font(run_left, size=size, bold=left_bold)
    # Tabs
    tab_stop = OxmlElement('w:tabs')
    tab = OxmlElement('w:tab')
    tab.set(qn('w:val'), 'right')
    tab.set(qn('w:pos'), '9360')  # ~6.5 inches
    tab_stop.append(tab)
    p._p.get_or_add_pPr().append(tab_stop)
    p.add_run('\t')
    run_right = p.add_run(right_text)
    set_font(run_right, size=size, italic=right_italic)
    return p

def add_subline(doc, left_italic, right_text='', size=9.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    run_left = p.add_run(left_italic)
    set_font(run_left, size=size, italic=True)
    if right_text:
        tab_stop = OxmlElement('w:tabs')
        tab = OxmlElement('w:tab')
        tab.set(qn('w:val'), 'right')
        tab.set(qn('w:pos'), '9360')
        tab_stop.append(tab)
        p._p.get_or_add_pPr().append(tab_stop)
        p.add_run('\t')
        run_right = p.add_run(right_text)
        set_font(run_right, size=size, italic=True)
    return p

def add_bullet(doc, text, size=9.5):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Inches(0.25)
    run = p.add_run(text)
    set_font(run, size=size)
    return p

# ===== HEADER =====
# (Name not visible in image — using placeholder based on context)
# The CV doesn't show name at top in the visible portion, starts directly with WORK EXPERIENCES

# ===== WORK EXPERIENCES =====
add_heading(doc, 'WORK EXPERIENCES', size=12, space_before=0)
add_hr(doc)

# AWS
add_two_col(doc, 'Amazon Web Services – SDE I, SDE II (April 2024 – present), AWS Clean Rooms', 'New York, NY')
add_subline(doc, 'Kotlin, TypeScript, SQL, AWS (EMR-S, DynamoDB, SFN, CW, S3, Redshift, etc.), Claude', 'August 2022 – Present')
add_bullet(doc, 'Launched AWS Clean Rooms – a privacy enhancing data collaboration service – from beta stage to GA, worked on various components ranging from building the compiler/rewriter, control plane APIs, data storage, and query/EMR job execution.')
add_bullet(doc, 'Designed and built multiple features such as the Rewriter that enforces analysis rules (aggregations/list) set by customers, enabling AutoML that applies the model at the end of the query result to further mask personal data, enabling differential privacy and identity mapping, restricting allowed output columns in the final result, correctness testing, execution of queries on EMR-S, and recently launched adding PySpark support in addition to our existing SQL query execution mode.')
add_bullet(doc, 'Worked closely with Amazon Advertising, AWS Marketplace, Publisher Cloud, and other advertisers from onboarding to meet their privacy requirements and help enable their campaign set up, create measurement data, and extract audience data.')
add_bullet(doc, 'Operations work including building an incident response tooling system for security incidents using Step Functions, creating and unblocking pipelines, numerous metrics and alarms, integration tests and canary testing on top of on-call work.')

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# Amazon Software Development Engineer
add_two_col(doc, 'Amazon – Software Development Engineer, Classification & Policy Platform', 'Bay Area, CA')
add_subline(doc, 'Java, TypeScript, AWS, Amazon Internal Tools/Pipelines', 'August 2021 – August 2022')
add_bullet(doc, 'Led and executed an error message management project to surface error messages on our model registration page and to the project, when model registration failed, customers had to open a ticket each time to find out the cause of the failure.')
add_bullet(doc, 'Designed and implemented a garbage collector system that monitors ML endpoints and suspends them once they are idle. When a model definition was not updated for a certain period of time, a CloudWatch alarm gets triggered which sends a SNS/SQS notification to the garbage collector that deletes the endpoint.')

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# Microsoft
add_two_col(doc, 'Microsoft – Software Engineering Intern, Update Platform Insights Team (Windows OS)', 'Redmond, WA')
add_subline(doc, 'Java, C#, Git, Azure, Bi-Weekly Agile, Cosmos, Anomaly', 'June 2020 – August 2020')
add_bullet(doc, 'Built a data pipeline that detects anomalies in Windows OS update errors using Scope (MS query language) and C#, utilizing the Holt-Winters algorithm to monitor error rates after analyzing telemetry data from ~700K Windows devices in Cosmos, a Microsoft relational database management system.')
add_bullet(doc, 'Implemented a scoring metric and a bug filing system that prioritizes the anomalies using confidence interval calculation.')

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# Text IQ
add_two_col(doc, 'Text IQ – Machine Learning Intern', 'New York, NY')
add_subline(doc, 'PyTorch, spaCy, NLTK, scikit-learn, NumPy, fastText', 'July 2019 – September 2019')
add_bullet(doc, 'Developed machine learning models that detect sexual harassment in text form (in emails and messages), including logistic regression models, neural network models, and a fastText model with pre-trained word vectors. Models yielded high accuracy on test set (BoW: 98.9%, TF-IDF: 98.6%, LSTM: 98.4%, fastText: 98.3%) and caught 67 relevant emails from the public Enron email set (total of ~100K emails).')

# ===== EDUCATION =====
add_heading(doc, 'EDUCATION', size=12)
add_hr(doc)

add_two_col(doc, 'Columbia University in the City of New York', 'September 2017 – May 2021')
add_subline(doc, 'Bachelor of Science in Computer Science, Intelligent Systems (AI/ML) Track')
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(1)
run = p.add_run('GPA: ')
set_font(run, size=9.5, bold=True)

p2 = doc.add_paragraph()
p2.paragraph_format.space_before = Pt(0)
p2.paragraph_format.space_after = Pt(1)
run2 = p2.add_run('Relevant Coursework: ')
set_font(run2, size=9.5, bold=True)
run2b = p2.add_run('Data Structures in Java, Advanced Programming in C/C++, Intro to Databases, Machine Learning, Artificial Intelligence, NLP, Natural Language Processing, Computer Vision, Dev Tech (Linux), Fundamentals of Computer Systems, Computational Aspects of Robotics, ML for Functional Genomics, SWE for AI Systems')
set_font(run2b, size=9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_two_col(doc, 'CU IoT Privacy Preserving Elevator Monitor (Research)', 'Spring Semester 2019')
add_subline(doc, 'React, Python, C, JavaScript')
add_bullet(doc, 'Designed an IoT monitoring device that automatically notifies the facilities staff when one of the elevators malfunctions.')
add_bullet(doc, 'Built the device using an Intel NUC with a camera; programmed with a cloud-based ML technique to read elevator panels.')

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_two_col(doc, 'Artists Reaching Out – Volunteer Work (Treasurer)', 'September 2017 – August 2021')
add_bullet(doc, 'Volunteer weekly at multiple sites (homeless shelter, school), bringing arts education to about 80 underprivileged children.')

# ===== SKILLS =====
add_heading(doc, 'SKILLS', size=12)
add_hr(doc)

skills_data = [
    ('Languages:', '(advanced): Python, Kotlin, Java, TypeScript (proficient): C++, SQL (familiar): C#, HTML, CSS, React, R'),
    ('Technologies / Tools:', 'AWS, Git, Linux, Claude, Amazon Q, ChatGPT, PyTorch, scikit-learn, Asana, Adobe Photoshop'),
    ('Interests:', 'Painting, Cindy Sherman photography, culinary arts, yoga, A24 films, mentoring/tutoring women in STEM'),
    ('Awards:', "Dean's List, 2017 Presidential Scholar (2 students per state), 1st at Computer Science Louisiana State Rally (2017)"),
]

for label, value in skills_data:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run_label = p.add_run(label + ' ')
    set_font(run_label, size=9.5, bold=True)
    run_val = p.add_run(value)
    set_font(run_val, size=9.5)

output_path = r'C:\Users\Admin\Desktop\CV\CV_Extracted.docx'
doc.save(output_path)
print(f'Saved to {output_path}')
