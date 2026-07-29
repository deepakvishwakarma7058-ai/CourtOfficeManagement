from django.db.models import Q
from django.shortcuts import render, redirect
from .models import Case, Hearing, Document
from .forms import CaseForm, HearingForm, DocumentForm
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required

from django.db.models import Count
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from django.http import HttpResponse

from openpyxl import Workbook
from django.http import HttpResponse
from .decorators import admin_required, clerk_or_admin_required

class NumberedCanvas(canvas.Canvas):
    def draw_page_number(self):
        page = self.getPageNumber()
        self.setFont("Helvetica", 9)
        self.drawRightString(560, 20, f"Page {page}")

    def showPage(self):
        self.draw_page_number()
        super().showPage()

    def save(self):
        self.draw_page_number()
        super().save()

@login_required

def home(request):
    total_cases = Case.objects.count()
    pending_cases = Case.objects.filter(status="Pending").count()
    running_cases = Case.objects.filter(status="Running").count()
    closed_cases = Case.objects.filter(status="Closed").count()

    today = date.today()

    todays_hearings = Hearing.objects.filter(
        hearing_date=today
    ).select_related("case")

    upcoming_hearings = Hearing.objects.filter(
        hearing_date__gt=today,
        hearing_date__lte=today + timedelta(days=7)
    ).select_related("case").order_by("hearing_date")

    recent_cases = Case.objects.order_by("-id")[:5]

    context = {
        "total_cases": total_cases,
        "pending_cases": pending_cases,
        "running_cases": running_cases,
        "closed_cases": closed_cases,
        "todays_hearings": todays_hearings,
        "upcoming_hearings": upcoming_hearings,
        "recent_cases": recent_cases,
    }

    return render(request, "home.html", context)

@login_required
@clerk_or_admin_required
def case_list(request):
    query = request.GET.get("q")

    if query:
        cases = Case.objects.filter(
            Q(case_number__icontains=query) |
            Q(case_title__icontains=query) |
            Q(petitioner__icontains=query) |
            Q(respondent__icontains=query) |
            Q(advocate_name__icontains=query) |
            Q(judge_name__icontains=query) |
            Q(court_name__icontains=query)
        )
    else:
        cases = Case.objects.all()

    return render(request, "case_list.html", {
        "cases": cases,
        "query": query,
    })

@login_required
@clerk_or_admin_required
def add_case(request):
    if request.method == 'POST':
        form = CaseForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('case_list')

    else:
        form = CaseForm()

    return render(request, 'add_case.html', {
        'form': form
    })

@login_required
@clerk_or_admin_required
def edit_case(request, id):
    case = Case.objects.get(id=id)

    if request.method == "POST":
        form = CaseForm(request.POST, instance=case)

        if form.is_valid():
            form.save()
            return redirect("case_list")

    else:
        form = CaseForm(instance=case)

    return render(request, "add_case.html", {
        "form": form
    })

@login_required
@admin_required
def delete_case(request, id):
    case = Case.objects.get(id=id)

    if request.method == "POST":
        case.delete()
        return redirect("case_list")

    return render(request, "delete_case.html", {
        "case": case
    })

@login_required
@clerk_or_admin_required
def add_hearing(request):

    if request.method == "POST":
        form = HearingForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("hearing_list")

    else:
        form = HearingForm()

    return render(request, "add_hearing.html", {
        "form": form
    })

@login_required
@clerk_or_admin_required
def hearing_list(request):
    hearings = Hearing.objects.all().order_by("-hearing_date")

    return render(request, "hearing_list.html", {
        "hearings": hearings
    })

@login_required
@clerk_or_admin_required
def case_detail(request, id):
    case = Case.objects.get(id=id)

    hearings = Hearing.objects.filter(
        case=case
    ).order_by("-hearing_date")

    documents = case.documents.all()

    return render(request, "case_detail.html", {
        "case": case,
        "hearings": hearings,
        "documents": documents,
    })

@login_required
@clerk_or_admin_required
def upload_document(request, id):
    case = Case.objects.get(id=id)

    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)

        if form.is_valid():
            document = form.save(commit=False)
            document.case = case
            document.save()

            return redirect("case_detail", id=case.id)

    else:
        form = DocumentForm()

    return render(request, "upload_document.html", {
        "form": form,
        "case": case,
    })

@login_required
@clerk_or_admin_required
def reports(request):
    return render(request, "reports.html")

@clerk_or_admin_required
def all_cases_report(request):
    cases = Case.objects.all().order_by("case_number")

    return render(request, "all_cases_report.html", {
        "cases": cases
    })

class NumberedCanvas(canvas.Canvas):
    def draw_page_number(self):
        page = self.getPageNumber()
        self.setFont("Helvetica", 9)
        self.drawRightString(560, 20, f"Page {page}")

    def showPage(self):
        self.draw_page_number()
        super().showPage()

    def save(self):
        self.draw_page_number()
        super().save()

@login_required
@clerk_or_admin_required
def all_cases_pdf(request):

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="All_Cases_Report.pdf"'

    doc = SimpleDocTemplate(
        response,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30,
    )

    styles = getSampleStyleSheet()

    title_style = styles["Heading1"]
    title_style.alignment = TA_CENTER

    normal = styles["Normal"]

    elements = []

    # Main Title
    elements.append(
        Paragraph(
            "COURT OFFICE MANAGEMENT SYSTEM",
            title_style,
        )
    )

    # Report Title
    elements.append(
        Paragraph(
            "<b>All Cases Report</b>",
            styles["Heading2"],
        )
    )

    from datetime import datetime

    # Report Date
    elements.append(
        Paragraph(
            f"Report Generated: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            normal,
        )
    )

    # Total Cases
    elements.append(
        Paragraph(
            f"Total Cases: {Case.objects.count()}",
            normal,
        )
    )

    elements.append(Spacer(1, 0.3 * inch))

    # Table Header
    data = [[
        "Case No",
        "Title",
        "Petitioner",
        "Respondent",
        "Status"
    ]]

    # Table Data
    cases = Case.objects.all().order_by("case_number")

    for case in cases:
        data.append([
            case.case_number,
            case.case_title,
            case.petitioner,
            case.respondent,
            case.status,
        ])

    table = Table(
        data,
        colWidths=[80, 140, 100, 100, 70]
    )

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("FONTSIZE", (0, 0), (-1, -1), 9),

        ("GRID", (0, 0), (-1, -1), 1, colors.grey),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
            [colors.white, colors.beige]),

        ("ALIGN", (0, 0), (-1, -1), "CENTER"),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),

    ]))

    elements.append(table)

    doc.build(
        elements,
        canvasmaker=NumberedCanvas,
    )

    return response

@login_required
@clerk_or_admin_required
def all_cases_excel(request):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "All Cases"

    headers = [
        "Case Number",
        "Title",
        "Petitioner",
        "Respondent",
        "Advocate",
        "Judge",
        "Court",
        "Status",
    ]

    for col_num, header in enumerate(headers, 1):
        sheet.cell(row=1, column=col_num).value = header

    cases = Case.objects.all().order_by("case_number")

    row = 2
    for case in cases:
        sheet.cell(row=row, column=1).value = case.case_number
        sheet.cell(row=row, column=2).value = case.case_title
        sheet.cell(row=row, column=3).value = case.petitioner
        sheet.cell(row=row, column=4).value = case.respondent
        sheet.cell(row=row, column=5).value = case.advocate_name
        sheet.cell(row=row, column=6).value = case.judge_name
        sheet.cell(row=row, column=7).value = case.court_name
        sheet.cell(row=row, column=8).value = case.status
        row += 1

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="All_Cases_Report.xlsx"'

    workbook.save(response)

    return response