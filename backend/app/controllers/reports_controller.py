import io
import pandas as pd
from flask import Blueprint, request, make_response, jsonify
from flask_jwt_extended import jwt_required
from app.repositories import ticket_repo
from app.utils import admin_required
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors

reports_bp = Blueprint('reports', __name__)

def get_filtered_tickets():
    query = ticket_repo.model.query.filter_by(is_deleted=False)
    
    status = request.args.get('status')
    if status: query = query.filter_by(status=status)
        
    priority = request.args.get('priority')
    if priority: query = query.filter_by(priority=priority)
        
    department_id = request.args.get('department_id')
    if department_id: query = query.filter_by(department_id=department_id)
        
    agent_id = request.args.get('agent_id')
    if agent_id: query = query.filter_by(assigned_to=agent_id)
        
    # Date filtering (simple)
    start_date = request.args.get('start_date')
    if start_date:
        query = query.filter(ticket_repo.model.created_at >= start_date)
    end_date = request.args.get('end_date')
    if end_date:
        query = query.filter(ticket_repo.model.created_at <= end_date)
        
    tickets = query.all()
    
    data = []
    for t in tickets:
        data.append({
            "Ticket Number": t.ticket_number,
            "Subject": t.subject,
            "Category": t.category,
            "Priority": t.priority,
            "Status": t.status,
            "Department": t.department.name if t.department else "N/A",
            "Customer": t.customer.name if t.customer else "N/A",
            "Assigned Agent": t.agent.name if t.agent else "N/A",
            "Created At": t.created_at.strftime("%Y-%m-%d %H:%M:%S") if t.created_at else "N/A",
            "Resolved At": t.resolved_at.strftime("%Y-%m-%d %H:%M:%S") if t.resolved_at else "N/A",
            "Resolution Time (Mins)": t.resolution_time if t.resolution_time else "N/A"
        })
    return data

@reports_bp.route('/export/csv', methods=['GET'])
@jwt_required()
@admin_required()
def export_csv():
    data = get_filtered_tickets()
    df = pd.DataFrame(data)
    
    output = io.StringIO()
    df.to_csv(output, index=False)
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=tickets_export_{datetime.now().strftime('%Y%m%d')}.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@reports_bp.route('/export/excel', methods=['GET'])
@jwt_required()
@admin_required()
def export_excel():
    data = get_filtered_tickets()
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Tickets')
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=tickets_export_{datetime.now().strftime('%Y%m%d')}.xlsx"
    response.headers["Content-type"] = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return response

@reports_bp.route('/export/pdf', methods=['GET'])
@jwt_required()
@admin_required()
def export_pdf():
    data = get_filtered_tickets()
    if not data:
        return jsonify({"error": "No data found"}), 404
        
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter)
    
    # Headers
    headers = list(data[0].keys())
    # Take only first 6 columns to fit page
    display_headers = headers[:6]
    
    table_data = [display_headers]
    for row in data:
        table_data.append([str(row[h]) for h in display_headers])
        
    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    doc.build([table])
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=tickets_export_{datetime.now().strftime('%Y%m%d')}.pdf"
    response.headers["Content-type"] = "application/pdf"
    return response
