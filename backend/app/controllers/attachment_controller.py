import os
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app.repositories import attachment_repo, ticket_repo
from app.utils import allowed_file
from app.extensions import db
import uuid

attachment_bp = Blueprint('attachments', __name__)

@attachment_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if file and allowed_file(file.filename, current_app.config['ALLOWED_EXTENSIONS']):
        filename = secure_filename(file.filename)
        # Create a unique filename to prevent collisions
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        
        file.save(file_path)
        
        ticket_id = request.form.get('ticket_id')
        comment_id = request.form.get('comment_id')
        user_id = get_jwt_identity()
        
        attachment = attachment_repo.create(
            ticket_id=ticket_id if ticket_id else None,
            comment_id=comment_id if comment_id else None,
            uploaded_by=user_id,
            file_name=unique_filename,
            original_filename=filename,
            file_path=file_path,
            mime_type=file.content_type,
            size=os.path.getsize(file_path)
        )
        
        return jsonify({
            "message": "File uploaded successfully",
            "id": attachment.id,
            "file_name": attachment.original_filename
        }), 201
        
    return jsonify({"error": "File type not allowed"}), 400

@attachment_bp.route('/<int:attachment_id>/download', methods=['GET'])
@jwt_required()
def download_file(attachment_id):
    attachment = attachment_repo.get_by_id(attachment_id)
    if not attachment:
        return jsonify({"error": "File not found"}), 404
        
    # TODO: Add proper permission check based on ticket ownership/assignment
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], attachment.file_name, as_attachment=True, download_name=attachment.original_filename)
