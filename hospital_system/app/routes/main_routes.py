from flask import Blueprint, render_template, request, jsonify, session
from app.services.query_service import get_hospitals, get_all_doctors, get_hospital_details
from app.services.chatbot import get_chatbot_response
from app.services.chat_booking_service import process_chat_message

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/search')
def search():
    query = request.args.get('q', '').lower()
    all_hospitals = get_hospitals()
    all_doctors = get_all_doctors()
    
    hospital_dict = {h.get('id'): h for h in all_hospitals}
    for doc in all_doctors:
        doc['hospital'] = hospital_dict.get(doc.get('hospital_id'))
        
    for h in all_hospitals:
        h['doctors'] = [d for d in all_doctors if d.get('hospital_id') == h.get('id')]
        
    if query:
        # Search by Hospital Name, Location, or Doctor Specialization
        filtered_hospitals = set()
        # use indices instead of hash to keep it simple or convert dictionaries to hashable formats
        for h in all_hospitals:
            if query in h.get('name', '').lower() or query in (h.get('location') or '').lower():
                filtered_hospitals.add(h['id'])
            for d in h['doctors']:
                if query in d.get('specialization', '').lower():
                    filtered_hospitals.add(h['id'])
        hospitals = [h for h in all_hospitals if h['id'] in filtered_hospitals]
    else:
        hospitals = all_hospitals
        
    return render_template('search_results.html', hospitals=hospitals, query=query)

@main.route('/hospital/<hospital_id>')
def hospital_detail(hospital_id):
    hospital = get_hospital_details(hospital_id)
    if not hospital:
        return "Hospital not found", 404
        
    all_doctors = get_all_doctors()
    hospital['doctors'] = [d for d in all_doctors if d.get('hospital_id') == hospital_id]
    return render_template('hospital_detail.html', hospital=hospital)

@main.route('/api/chatbot', methods=['POST'])
def chatbot_api():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not str(data.get('message', '')).strip():
        return jsonify({'error': 'Invalid request'}), 400
        
    message = str(data['message'])[:1000]
    user_id = session.get('user_uid', '')  # Empty string for unauthenticated guests

    # Build db_context for the general chatbot fallback
    doctors = get_all_doctors()
    hospitals = get_hospitals()
    hospital_dict = {h.get('id'): h.get('name') for h in hospitals}
    
    db_context = "Available Doctors:\n"
    for doc in doctors:
        hospital_name = hospital_dict.get(doc.get('hospital_id'), "Unknown Hospital")
        db_context += f"- {doc.get('name')} (Specialization: {doc.get('specialization')}, Availability: {doc.get('availability', 'N/A')}) at {hospital_name}\n"

    # Route through the stateful booking engine
    response_msg = process_chat_message(user_id, message, db_context=db_context,
                                        can_book=session.get('user_role') == 'USER')
    
    return jsonify({'reply': response_msg})

