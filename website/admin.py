from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from functools import wraps
from .models import Program, db

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.', category='error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/admin/dashboard')
@login_required
@admin_required
def dashboard():
    return render_template("admin/dashboard.html")

@admin.route('/admin/programs', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_programs():
    if request.method == 'POST':
        if 'add' in request.form:
            code = request.form.get('code')
            name = request.form.get('name')
            if not code or not name:
                flash('Code and Name are required.', category='error')
            elif Program.query.filter_by(code=code).first():
                flash('Program code already exists.', category='error')
            else:
                new_program = Program(code=code, name=name)
                db.session.add(new_program)
                db.session.commit()
                flash('Program added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            program = Program.query.get(id)
            if program:
                program.code = request.form.get('code')
                program.name = request.form.get('name')
                db.session.commit()
                flash('Program updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            program = Program.query.get(id)
            if program:
                db.session.delete(program)
                db.session.commit()
                flash('Program deleted!', category='success')
                
    programs = Program.query.all()
    return render_template("admin/programs.html", programs=programs)

@admin.route('/admin/teams', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_teams():
    from .models import Team
    if request.method == 'POST':
        if 'add' in request.form:
            name = request.form.get('name')
            program_id = request.form.get('program_id')
            order = request.form.get('order', type=int, default=0)
            
            if not name or not program_id:
                flash('Name and Program are required.', category='error')
            else:
                new_team = Team(name=name, program_id=program_id, order=order)
                db.session.add(new_team)
                db.session.commit()
                flash('Team added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            team = Team.query.get(id)
            if team:
                team.name = request.form.get('name')
                team.program_id = request.form.get('program_id')
                team.order = request.form.get('order', type=int, default=0)
                db.session.commit()
                flash('Team updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            team = Team.query.get(id)
            if team:
                db.session.delete(team)
                db.session.commit()
                flash('Team deleted!', category='success')
                
    program_id = request.args.get('program_id')
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).order_by(Team.order).all()
    else:
        teams = Team.query.order_by(Team.order).all()
        
    programs = Program.query.order_by(Program.code).all()
    programs_data = [{'id': p.id, 'code': p.code, 'name': p.name} for p in programs]
    
    return render_template("admin/teams.html", teams=teams, programs=programs, programs_data=programs_data, current_filter=program_id)

@admin.route('/admin/api/teams')
@login_required
@admin_required
def api_teams():
    from flask import jsonify
    from .models import Team
    
    program_id = request.args.get('program_id')
    
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).order_by(Team.order).all()
    else:
        teams = Team.query.order_by(Team.order).all()
    
    teams_data = []
    for team in teams:
        teams_data.append({
            'id': team.id,
            'order': team.order or 0,
            'name': team.name,
            'program_id': team.program_id,
            'program_code': team.program.code
        })
    
    return jsonify(teams_data)

@admin.route('/admin/criteria', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_criteria():
    from .models import Category, Criterion
    if request.method == 'POST':
        if 'add_category' in request.form:
            name = request.form.get('name')
            if name:
                new_category = Category(name=name)
                db.session.add(new_category)
                db.session.commit()
                flash('Category added!', category='success')
        elif 'edit_category' in request.form:
            id = request.form.get('id')
            category = Category.query.get(id)
            if category:
                category.name = request.form.get('name')
                db.session.commit()
                flash('Category updated!', category='success')
        elif 'add_criterion' in request.form:
            name = request.form.get('name')
            max_score = request.form.get('max_score')
            category_id = request.form.get('category_id')
            if name and max_score and category_id:
                new_criterion = Criterion(name=name, max_score=int(max_score), category_id=category_id)
                db.session.add(new_criterion)
                db.session.commit()
                flash('Criterion added!', category='success')
        elif 'edit_criterion' in request.form:
            id = request.form.get('id')
            criterion = Criterion.query.get(id)
            if criterion:
                criterion.name = request.form.get('name')
                criterion.max_score = int(request.form.get('max_score'))
                db.session.commit()
                flash('Criterion updated!', category='success')
        elif 'delete_category' in request.form:
            id = request.form.get('id')
            category = Category.query.get(id)
            if category:
                for c in category.criteria:
                    db.session.delete(c)
                db.session.delete(category)
                db.session.commit()
                flash('Category deleted!', category='success')
        elif 'delete_criterion' in request.form:
            id = request.form.get('id')
            criterion = Criterion.query.get(id)
            if criterion:
                db.session.delete(criterion)
                db.session.commit()
                flash('Criterion deleted!', category='success')

    categories = Category.query.all()
    return render_template("admin/criteria.html", categories=categories)

@admin.route('/admin/users', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_users():
    from .models import User, Program
    from werkzeug.security import generate_password_hash
    
    if request.method == 'POST':
        if 'add' in request.form:
            username = request.form.get('username')
            password = request.form.get('password')
            program_id = request.form.get('program_id')
            name = request.form.get('name')
            role = request.form.get('role')
            
            if not username or not password or not role or not name:
                flash('Username, Password, Name and Role are required.', category='error')
            elif User.query.filter_by(username=username).first():
                flash('Username already exists.', category='error')
            else:
                new_user = User(
                    username=username,
                    password=generate_password_hash(password, method='pbkdf2:sha256'),
                    name=name,
                    role=role,
                    program_id=program_id if role == 'panel' else None
                )
                db.session.add(new_user)
                db.session.commit()
                flash('User added!', category='success')
        elif 'edit' in request.form:
            id = request.form.get('id')
            user = User.query.get(id)
            if user:
                user.username = request.form.get('username')
                user.name = request.form.get('name')
                user.role = request.form.get('role')
                user.program_id = request.form.get('program_id') if user.role == 'panel' else None
                
                new_pass = request.form.get('password')
                if new_pass:
                     user.password = generate_password_hash(new_pass, method='pbkdf2:sha256')
                     
                db.session.commit()
                flash('User updated!', category='success')
        elif 'delete' in request.form:
            id = request.form.get('id')
            user = User.query.get(id)
            if user:
                if user.username == 'admin':
                    flash('Cannot delete default admin account.', category='error')
                else:
                    db.session.delete(user)
                    db.session.commit()
                    flash('User deleted!', category='success')
                    
    users = User.query.all()
    programs = Program.query.all()
    return render_template("admin/users.html", users=users, programs=programs)

@admin.route('/admin/scoreboard')
@login_required
@admin_required
def scoreboard():
    from .models import Program, Category
    programs = Program.query.order_by(Program.code).all()
    categories = Category.query.all()
    return render_template("admin/scoreboard.html", programs=programs, categories=categories)

@admin.route('/admin/api/scoreboard')
@login_required
@admin_required
def api_scoreboard():
    from flask import jsonify
    from .models import Team, Score, Category
    
    program_id = request.args.get('program_id')
    
    if program_id and program_id != 'all':
        teams = Team.query.filter_by(program_id=program_id).all()
    else:
        teams = Team.query.all()

    categories = Category.query.all()

    team_data = []
    for team in teams:
        total = 0
        cat_scores = {str(c.id): 0 for c in categories} 
        
        scores = Score.query.filter_by(team_id=team.id).all()
        for s in scores:
            total += s.score_value
            cat_id_str = str(s.criterion.category_id)
            if cat_id_str in cat_scores:
                cat_scores[cat_id_str] += s.score_value
                
        team_data.append({
            'name': team.name,
            'program': team.program.code,
            'total_score': total,
            'cat_scores': cat_scores
        })
    
    overall_ranking = sorted(team_data, key=lambda x: x['total_score'], reverse=True)
    for i, team in enumerate(overall_ranking):
        team['rank'] = i + 1
        
    category_rankings = {}
    for cat in categories:
        cat_id_str = str(cat.id)
        sorted_cat = sorted(team_data, key=lambda x: x['cat_scores'][cat_id_str], reverse=True)
        
        cat_ranking = []
        for i, team in enumerate(sorted_cat):
            cat_ranking.append({
                'rank': i + 1,
                'name': team['name'],
                'program': team['program'],
                'score': team['cat_scores'][cat_id_str]
            })
        category_rankings[cat_id_str] = cat_ranking
        
    return jsonify({
        'overall': overall_ranking,
        'categories': category_rankings
    })

def get_local_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

@admin.route('/admin/connect')
@login_required
@admin_required
def connect_devices():
    import qrcode
    import io
    import base64
    
    try:
        import qrcode
    except ImportError:
        flash("Server restart required to load new dependencies.", "error")
        return redirect(url_for('admin.dashboard'))
    
    if 'localhost' in request.host or '127.0.0.1' in request.host:
        local_ip = get_local_ip()
        url = f"http://{local_ip}:5000"
    else:
        url = request.url_root.rstrip('/')
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return render_template("admin/connect.html", qr_code=img_str, url=url)


# -------------------------------------------------------------
# UPGRADED PDF + CSV (ZIP) GENERATION SYSTEM
# -------------------------------------------------------------
@admin.route('/admin/program/<int:program_id>/pdf')
@login_required
@admin_required
def generate_pdf(program_id):
    import os
    import io
    import csv
    import zipfile
    from datetime import datetime
    from flask import make_response, current_app
    from .models import Team, Category, Score, User, Program
    
    try:
        from fpdf import FPDF
    except ImportError:
        flash("Server restart required to load PDF dependencies.", "error")
        return redirect(url_for('admin.dashboard'))
    
    program = Program.query.get_or_404(program_id)
    teams = Team.query.filter_by(program_id=program.id).order_by(Team.order).all()
    categories = Category.query.all()
    panelists = User.query.filter_by(role='panel', program_id=program.id).all()
    num_panelists = len(panelists)
    
    # Calculate scores with Category and Panelist breakdown
    overall_rankings = []
    category_rankings = {cat.id: [] for cat in categories}

    for team in teams:
        # Dictionary for overall page
        team_overall = {
            'name': team.name,
            'category_scores': {cat.id: 0 for cat in categories},
            'total_score': 0
        }
        
        # Dictionary for category-specific pages
        team_cat_data = {cat.id: {
            'name': team.name,
            'panel_scores': {p.id: 0 for p in panelists},
            'raw_score': 0
        } for cat in categories}

        scores = Score.query.filter_by(team_id=team.id).all()
        for score in scores:
            cat_id = score.criterion.category_id
            panel_id = score.panel_id
            val = score.score_value
            
            # Accumulate overall
            team_overall['category_scores'][cat_id] += val
            team_overall['total_score'] += val
            
            # Accumulate category specific
            if panel_id in team_cat_data[cat_id]['panel_scores']:
                team_cat_data[cat_id]['panel_scores'][panel_id] += val
            team_cat_data[cat_id]['raw_score'] += val

        # -----------------------------------------------------------------
        # FIX: Averages calculation (Bounded to 100% logic per category)
        # -----------------------------------------------------------------
        sum_of_cat_averages = 0
        for cat in categories:
            cat_data = team_cat_data[cat.id]
            # Average for this specific category
            cat_data['average'] = round(cat_data['raw_score'] / num_panelists, 2) if num_panelists > 0 else 0
            sum_of_cat_averages += cat_data['average']
            category_rankings[cat.id].append(cat_data)

        # Overall Average = Sum of all category averages / Number of categories
        num_cats = len(categories)
        team_overall['average'] = round(sum_of_cat_averages / num_cats, 2) if num_cats > 0 else 0
        
        overall_rankings.append(team_overall)

    # Sort rankings
    overall_rankings.sort(key=lambda x: x['total_score'], reverse=True)
    for cat in categories:
        category_rankings[cat.id].sort(key=lambda x: x['raw_score'], reverse=True)
        
    # Get current timestamp for the report
    timestamp_str = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    
    # -------------------------------------------------------------
    # 1. GENERATE PDF
    # -------------------------------------------------------------
    class PDF(FPDF):
        def header(self):
            # Header Styling
            header_bg = os.path.join(current_app.root_path, 'static', 'images', 'header.png')
            if os.path.exists(header_bg):
                self.image(header_bg, x=0, y=0, w=297, h=38)
            else:
                self.set_fill_color(227, 82, 5)
                self.rect(0, 0, 297, 35, 'F')

            logo_path = os.path.join(current_app.root_path, 'static', 'images', 'JPCS OLD.png')
            if os.path.exists(logo_path):
                self.image(logo_path, x=12, y=4, w=25)

            self.set_text_color(255, 255, 255)
            self.set_xy(40, 4) 
            self.set_font('Times', '', 10) 
            self.cell(0, 5, "Camarines Sur Polytechnic Colleges", 0, 2, 'L')
            
            self.set_xy(40, 9) 
            self.cell(0, 5, "College of Computer Studies", 0, 2, 'L')
            
            self.set_xy(40, 14) 
            self.set_font('Times', 'B', 13) 
            self.cell(0, 6, "Junior Philippine Computer Society", 0, 2, 'L')
            
            self.set_xy(40, 20) 
            self.set_font('Times', 'B', 10) 
            self.cell(0, 5, "CSPC Chapter", 0, 2, 'L')

            self.set_y(40) 
            self.set_text_color(0, 0, 0) 
            self.set_font('Times', 'B', 16) 
            self.cell(0, 8, f"{program.code} - {program.name}", 0, 1, 'C')
            
            self.set_font('Times', 'I', 11) 
            self.cell(0, 5, 'Official Final Results', 0, 1, 'C')
            
            # Timestamp Generation Text
            self.set_font('Times', '', 9)
            self.set_text_color(100, 100, 100)
            self.cell(0, 5, f'Generated on: {timestamp_str}', 0, 1, 'C')
            
            self.ln(3)
            self.set_text_color(0, 0, 0) # Reset to black for tables
            
        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
            self.set_text_color(0, 0, 0) # Reset
            
        def render_table_header(self, cols):
            """Custom function to draw wrapped/multi_cell headers inside a row securely"""
            h = 12 # Tall enough for 2-3 lines of wrapped text
            x = self.get_x()
            y = self.get_y()
            self.set_font('Arial', 'B', 8)
            self.set_fill_color(200, 200, 200)
            
            for width, text in cols:
                # Draw the background and border box
                self.rect(x, y, width, h, 'DF')
                # Push long text slightly down for better centering
                y_offset = y + 2 if len(text) > 15 else y + 4
                self.set_xy(x, y_offset)
                # multi_cell allows the text to wrap automatically within the width
                self.multi_cell(width, 4, text, 0, 'C')
                x += width
                
            self.set_xy(10, y + h) # Reset Y to just below the new header block
            
    pdf = PDF(orientation='L', format='A4')
    
    # PAGE 1: OVERALL RANKINGS TABLE
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "OVERALL RANKINGS", 0, 1, 'C')
    
    col_w_rank = 15
    col_w_name = 50
    col_w_total = 20
    col_w_avg = 20
    
    num_cats = len(categories)
    available_width = pdf.w - 20 - col_w_rank - col_w_name - col_w_total - col_w_avg
    col_w_cat = available_width / num_cats if num_cats > 0 else 0
    
    header_cols = [(col_w_rank, "Rank"), (col_w_name, "Team Name")]
    for cat in categories:
        header_cols.append((col_w_cat, cat.name))
    header_cols.extend([(col_w_total, "Total Score"), (col_w_avg, "Average")])
    
    pdf.render_table_header(header_cols)
    
    pdf.set_font('Arial', '', 9)
    fill = False 
    for i, rank in enumerate(overall_rankings):
        pdf.set_fill_color(245, 245, 245) if fill else pdf.set_fill_color(255, 255, 255)
        
        pdf.cell(col_w_rank, 8, str(i + 1), 1, 0, 'C', True)
        pdf.cell(col_w_name, 8, rank['name'], 1, 0, 'L', True)
        for cat in categories:
            val = rank['category_scores'].get(cat.id, 0)
            pdf.cell(col_w_cat, 8, str(val), 1, 0, 'C', True)
        pdf.cell(col_w_total, 8, str(rank['total_score']), 1, 0, 'C', True)
        pdf.cell(col_w_avg, 8, f"{rank['average']:.2f}", 1, 1, 'C', True)
        
        fill = not fill 

    # SUBSEQUENT PAGES: CATEGORY RANKINGS TABLES
    for cat in categories:
        pdf.add_page()
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, f"CATEGORY: {cat.name.upper()}", 0, 1, 'C')
        
        col_w_raw = 25
        col_w_avg = 25
        avail_w_panels = pdf.w - 20 - col_w_rank - col_w_name - col_w_raw - col_w_avg
        col_w_panel = avail_w_panels / num_panelists if num_panelists > 0 else 0
        
        cat_headers = [(col_w_rank, "Rank"), (col_w_name, "Team Name")]
        for p in panelists:
            panel_name = p.name if p.name else p.username
            cat_headers.append((col_w_panel, panel_name))
        cat_headers.extend([(col_w_raw, "Raw Score"), (col_w_avg, "Average")])
        
        pdf.render_table_header(cat_headers)
        
        pdf.set_font('Arial', '', 9)
        fill = False
        for i, rank in enumerate(category_rankings[cat.id]):
            pdf.set_fill_color(245, 245, 245) if fill else pdf.set_fill_color(255, 255, 255)
            
            pdf.cell(col_w_rank, 8, str(i + 1), 1, 0, 'C', True)
            pdf.cell(col_w_name, 8, rank['name'], 1, 0, 'L', True)
            for p in panelists:
                val = rank['panel_scores'].get(p.id, 0)
                pdf.cell(col_w_panel, 8, str(val), 1, 0, 'C', True)
            pdf.cell(col_w_raw, 8, str(rank['raw_score']), 1, 0, 'C', True)
            pdf.cell(col_w_avg, 8, f"{rank['average']:.2f}", 1, 1, 'C', True)
            fill = not fill

    # FORMULAS & SIGNATORIES PAGE
    pdf.add_page()
    
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, "COMPUTATION FORMULAS", 0, 1, 'L')
    pdf.ln(2)
    
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(0, 6, "1. Per-Category Average", 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, "Calculated by dividing the total raw points given by all panelists in a specific category by the total number of panelists.", 0, 1, 'L')
    pdf.set_font('Arial', 'I', 10)
    pdf.cell(0, 6, "Formula: Category Average = (Sum of Panelists' Scores for the Category) / Number of Panelists", 0, 1, 'L')
    pdf.ln(5)
    
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(0, 6, "2. Overall Average", 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, "Calculated by summing all the category averages of a team and dividing it by the total number of categories.", 0, 1, 'L')
    pdf.set_font('Arial', 'I', 10)
    pdf.cell(0, 6, "Formula: Overall Average = (Sum of all Category Averages) / Number of Categories", 0, 1, 'L')
    
    pdf.ln(15)
    
    # Calculate if we need a page break to keep all signatures together
    max_rows = (len(panelists) - 1) // 4 + 1 if panelists else 0
    required_sig_height = 20 + (max_rows * 40) + 40 # 20 for title, 40 per row, 40 for admin
    
    if pdf.get_y() + required_sig_height > 185:
        pdf.add_page()
        
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Certified Correct:", 0, 1, 'L')
    pdf.ln(10)
    
    y_start = pdf.get_y()
    x_start = 10
    sig_width = 60
    margin = 10
    
    for i, panel in enumerate(panelists):
        x = x_start + (i % 4) * (sig_width + margin)
        y = y_start + (i // 4) * 40
        
        pdf.set_xy(x, y)
        pdf.cell(sig_width, 10, "____________________", 0, 2, 'C')
        pdf.cell(sig_width, 5, panel.name if panel.name else panel.username, 0, 2, 'C')
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(sig_width, 5, "Panel Member", 0, 2, 'C')
        pdf.set_font('Arial', 'B', 12) 
        
    admin_y = y_start + (max_rows * 40) + 10
    pdf.set_xy(10, admin_y)
    admin_user = User.query.filter_by(role='admin').first()
    if admin_user:
        pdf.cell(0, 10, "____________________", 0, 1, 'C')
        pdf.cell(0, 5, admin_user.name if admin_user.name else "Administrator", 0, 1, 'C')
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(0, 5, "Head Tabulator", 0, 1, 'C')
        
    pdf_bytes = pdf.output(dest='S').encode('latin-1')

    # -------------------------------------------------------------
    # 2. GENERATE CSV
    # -------------------------------------------------------------
    csv_io = io.StringIO()
    csv_writer = csv.writer(csv_io)
    
    # -- Overall Data --
    csv_writer.writerow(['OVERALL RANKINGS'])
    overall_header = ['Rank', 'Team Name']
    for cat in categories:
        overall_header.append(cat.name)
    overall_header.extend(['Total Score', 'Average'])
    csv_writer.writerow(overall_header)
    
    for i, rank in enumerate(overall_rankings):
        row = [str(i + 1), rank['name']]
        for cat in categories:
            row.append(str(rank['category_scores'].get(cat.id, 0)))
        row.extend([str(rank['total_score']), f"{rank['average']:.2f}"])
        csv_writer.writerow(row)
        
    csv_writer.writerow([]) # Empty spacer row
    
    # -- Category Breakdowns Data --
    for cat in categories:
        csv_writer.writerow([f'CATEGORY: {cat.name.upper()}'])
        cat_header = ['Rank', 'Team Name']
        for p in panelists:
            cat_header.append(p.name if p.name else p.username)
        cat_header.extend(['Raw Score', 'Average'])
        csv_writer.writerow(cat_header)
        
        for i, rank in enumerate(category_rankings[cat.id]):
            row = [str(i + 1), rank['name']]
            for p in panelists:
                row.append(str(rank['panel_scores'].get(p.id, 0)))
            row.extend([str(rank['raw_score']), f"{rank['average']:.2f}"])
            csv_writer.writerow(row)
            
        csv_writer.writerow([])
        
    csv_bytes = csv_io.getvalue().encode('utf-8')

    # -------------------------------------------------------------
    # 3. PACKAGE INTO ZIP FILE
    # -------------------------------------------------------------
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr(f'{program.code}_results.pdf', pdf_bytes)
        zip_file.writestr(f'{program.code}_results.csv', csv_bytes)
        
    zip_buffer.seek(0)
    
    response = make_response(zip_buffer.read())
    response.headers['Content-Type'] = 'application/zip'
    response.headers['Content-Disposition'] = f'attachment; filename={program.code}_results.zip'
    return response