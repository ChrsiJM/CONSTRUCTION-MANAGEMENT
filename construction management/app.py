# app.py - FIXED VERSION to work with enhanced models.py
# Main Flask application for Kenyan Construction Cost Estimation System

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, make_response, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import sys

# Import database models
from database import db, User, Project, Stage, Material, ProjectMaterial, LabourCost, TransportCost, ProjectSchedule, \
    ActualExpense, Estimate
from models import KenyanConstructionEstimator
from utils import generate_comparison_chart, generate_pdf_report, format_currency, calculate_variance, \
    validate_project_inputs

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'kenya-construction-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///kenya_constructions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions with app
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Context processor to make now() available in templates
@app.context_processor
def utility_processor():
    return {'now': datetime.now}


# Routes
@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        company_name = request.form.get('company_name')
        phone = request.form.get('phone')

        # Check if user exists
        user_exists = User.query.filter_by(username=username).first()
        email_exists = User.query.filter_by(email=email).first()

        if user_exists:
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))

        if email_exists:
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))

        # Create new user
        hashed_password = generate_password_hash(password)
        new_user = User(
            username=username,
            email=email,
            password=hashed_password,
            company_name=company_name,
            phone=phone
        )

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard showing all projects"""
    projects = Project.query.filter_by(user_id=current_user.id).all()

    # Calculate summary statistics
    total_projects = len(projects)
    total_estimated = sum(p.estimated_total_cost for p in projects)
    total_actual = sum(p.actual_total_cost for p in projects)
    in_progress = sum(1 for p in projects if p.status == 'In Progress')
    completed = sum(1 for p in projects if p.status == 'Completed')

    return render_template('dashboard.html',
                           projects=projects,
                           total_projects=total_projects,
                           total_estimated=total_estimated,
                           total_actual=total_actual,
                           in_progress=in_progress,
                           completed=completed)


@app.route('/create_project', methods=['GET', 'POST'])
@login_required
def create_project():
    """Create a new construction project"""
    if request.method == 'POST':
        project_name = request.form.get('project_name')
        building_type = request.form.get('building_type')
        length = float(request.form.get('length'))
        width = float(request.form.get('width'))
        floors = int(request.form.get('floors', 1))
        location = request.form.get('location')

        # Validate inputs
        errors = validate_project_inputs(length, width, floors)
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('create_project'))

        # Create project
        new_project = Project(
            project_name=project_name,
            building_type=building_type,
            length=length,
            width=width,
            floors=floors,
            location=location,
            user_id=current_user.id,
            status='Planning',
            estimated_total_cost=0,
            actual_total_cost=0
        )

        db.session.add(new_project)
        db.session.commit()

        flash(f'Project "{project_name}" created successfully!', 'success')
        return redirect(url_for('project_detail', project_id=new_project.id))

    # GET request - show form
    building_types = KenyanConstructionEstimator.BUILDING_TYPES.keys()
    return render_template('create_project.html', building_types=building_types)


@app.route('/project/<int:project_id>')
@login_required
def project_detail(project_id):
    """View project details with estimates"""
    project = Project.query.get_or_404(project_id)

    # Check ownership
    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    # Get all estimates for this project (newest first)
    estimates = Estimate.query.filter_by(project_id=project_id).order_by(Estimate.created_at.desc()).all()

    # Calculate totals
    total_materials = sum(e.material_cost for e in estimates)
    total_labour = sum(e.labour_cost for e in estimates)
    total_estimated = sum(e.total_cost for e in estimates)

    # Update project totals
    project.estimated_total_cost = total_estimated
    db.session.commit()

    return render_template('project_detail.html',
                           project=project,
                           estimates=estimates,
                           total_materials=total_materials,
                           total_labour=total_labour,
                           total_estimated=total_estimated)


@app.route('/project/<int:project_id>/estimate/stage', methods=['GET', 'POST'])
@login_required
def estimate_stage(project_id):
    """Select stage to estimate"""
    project = Project.query.get_or_404(project_id)

    # Check if project belongs to current user
    if project.user_id != current_user.id:
        flash('You do not have permission to access this project', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        stage_name = request.form.get('stage_name')
        construction_type = request.form.get('construction_type')

        if not stage_name or not construction_type:
            flash('Please select both stage and construction type', 'warning')
            return redirect(request.url)

        # Store in session for the next step
        session['temp_construction_type'] = construction_type

        # Redirect to material selection based on stage
        if stage_name in ['Foundation', 'Wall Construction']:
            return redirect(url_for('stage_stone_selection', project_id=project.id, stage_name=stage_name))
        elif stage_name == 'Roofing':
            return redirect(url_for('stage_roofing_selection', project_id=project.id, stage_name=stage_name))
        elif stage_name == 'Painting':
            return redirect(url_for('stage_painting_selection', project_id=project.id, stage_name=stage_name))
        else:
            # For stages without material selection, go straight to calculation
            return redirect(url_for('calculate_stage',
                                    project_id=project.id,
                                    stage_name=stage_name,
                                    construction_type=construction_type))

    # Get list of stages that haven't been estimated yet
    estimated_stages = [e.stage_name for e in project.estimates]
    all_stages = KenyanConstructionEstimator.get_all_stages()

    # Filter out stages that already have estimates
    available_stages = [s for s in all_stages if s not in estimated_stages]

    # Construction types as list of dicts for the form
    construction_types = [
        {'id': k, 'name': v['name']}
        for k, v in KenyanConstructionEstimator.CONSTRUCTION_TYPES.items()
    ]

    return render_template('estimate_stage.html',
                           project=project,
                           stages=available_stages,
                           construction_types=construction_types)


@app.route('/project/<int:project_id>/stage/<stage_name>/stone', methods=['GET', 'POST'])
@login_required
def stage_stone_selection(project_id, stage_name):
    """Stone selection for foundation and walling"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    construction_type = session.get('temp_construction_type', 'stone')

    if request.method == 'POST':
        stone_type = request.form.get('stone_type')
        cement_type = request.form.get('cement_type', 'Bamburi')
        sand_type = request.form.get('sand_type', 'River sand')

        return redirect(url_for('calculate_stage',
                                project_id=project.id,
                                stage_name=stage_name,
                                construction_type=construction_type,
                                stone_type=stone_type,
                                cement_type=cement_type,
                                sand_type=sand_type))

    stone_types = KenyanConstructionEstimator.STONE_TYPES
    cement_types = KenyanConstructionEstimator.CEMENT_TYPES
    sand_types = KenyanConstructionEstimator.SAND_TYPES

    return render_template('stage_stone_selection.html',
                           project=project,
                           stage_name=stage_name,
                           construction_type=construction_type,
                           stone_types=stone_types,
                           cement_types=cement_types,
                           sand_types=sand_types)


@app.route('/project/<int:project_id>/stage/<stage_name>/roofing', methods=['GET', 'POST'])
@login_required
def stage_roofing_selection(project_id, stage_name):
    """Roofing material selection"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    construction_type = session.get('temp_construction_type', 'stone')

    if request.method == 'POST':
        roofing_type = request.form.get('roofing_type')

        return redirect(url_for('calculate_stage',
                                project_id=project.id,
                                stage_name=stage_name,
                                construction_type=construction_type,
                                roofing_type=roofing_type))

    roofing_types = KenyanConstructionEstimator.ROOFING_TYPES

    return render_template('stage_roofing_selection.html',
                           project=project,
                           stage_name=stage_name,
                           construction_type=construction_type,
                           roofing_types=roofing_types)


@app.route('/project/<int:project_id>/stage/<stage_name>/painting', methods=['GET', 'POST'])
@login_required
def stage_painting_selection(project_id, stage_name):
    """Paint selection"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    construction_type = session.get('temp_construction_type', 'stone')

    if request.method == 'POST':
        paint_type = request.form.get('paint_type')

        return redirect(url_for('calculate_stage',
                                project_id=project.id,
                                stage_name=stage_name,
                                construction_type=construction_type,
                                paint_type=paint_type))

    paint_types = KenyanConstructionEstimator.PAINT_TYPES

    return render_template('stage_painting_selection.html',
                           project=project,
                           stage_name=stage_name,
                           construction_type=construction_type,
                           paint_types=paint_types)


@app.route('/project/<int:project_id>/estimate/<stage_name>/<construction_type>', methods=['GET'])
@login_required
def calculate_stage(project_id, stage_name, construction_type):
    """Calculate specific stage estimate with all parameters"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    # Get all parameters from request
    stone_type = request.args.get('stone_type')
    cement_type = request.args.get('cement_type', 'Bamburi')
    sand_type = request.args.get('sand_type', 'River sand')
    ballast_type = request.args.get('ballast_type', '3/4" ballast')
    steel_quality = request.args.get('steel_quality', 'KS 95')
    roofing_type = request.args.get('roofing_type')
    paint_type = request.args.get('paint_type')

    # Check if already estimated
    existing = Estimate.query.filter_by(
        project_id=project.id,
        stage_name=stage_name
    ).first()

    if existing:
        flash(f'{stage_name} has already been estimated. View the result below.', 'info')
        return redirect(url_for('view_stage_result', estimate_id=existing.id))

    # Calculate estimate
    result = KenyanConstructionEstimator.estimate_stage_cost(
        project=project,
        stage_name=stage_name,
        construction_type=construction_type,
        stone_type=stone_type,
        cement_type=cement_type,
        sand_type=sand_type,
        ballast_type=ballast_type,
        steel_quality=steel_quality,
        roofing_type=roofing_type,
        paint_type=paint_type
    )

    # Save to database
    estimate = Estimate(
        project_id=project.id,
        user_id=current_user.id,
        stage_name=stage_name,
        construction_type=construction_type,
        material_cost=result['material_cost'],
        labour_cost=result['labour_cost'],
        subtotal=result['subtotal'],
        contingency=result['contingency'],
        total_cost=result['total_cost'],
        duration_days=result['duration_days'],
        details=result,
        created_at=datetime.now()
    )

    db.session.add(estimate)
    db.session.commit()

    flash(f'{stage_name} estimate calculated successfully!', 'success')
    return redirect(url_for('view_stage_result', estimate_id=estimate.id))


@app.route('/estimate/<int:estimate_id>')
@login_required
def view_stage_result(estimate_id):
    """View detailed stage estimate result"""
    estimate = Estimate.query.get_or_404(estimate_id)

    if estimate.user_id != current_user.id:
        flash('You do not have permission to view this estimate', 'danger')
        return redirect(url_for('dashboard'))

    return render_template('stage_result.html',
                           estimate=estimate,
                           result=estimate.details,
                           project=estimate.project)


@app.route('/project/<int:project_id>/estimates')
@login_required
def project_estimates(project_id):
    """View all estimates for a project"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('You do not have permission to view this project', 'danger')
        return redirect(url_for('dashboard'))

    # Get estimates in chronological order (newest first)
    estimates = Estimate.query.filter_by(project_id=project.id)\
        .order_by(Estimate.created_at.desc())\
        .all()

    return render_template('project_estimates.html',
                           project=project,
                           estimates=estimates)


@app.route('/estimate/<int:estimate_id>/delete', methods=['POST'])
@login_required
def delete_estimate(estimate_id):
    """Delete an estimate"""
    estimate = Estimate.query.get_or_404(estimate_id)

    if estimate.user_id != current_user.id:
        flash('You do not have permission to delete this estimate', 'danger')
        return redirect(url_for('dashboard'))

    project_id = estimate.project_id
    db.session.delete(estimate)
    db.session.commit()

    flash('Estimate deleted successfully', 'success')
    return redirect(url_for('project_estimates', project_id=project_id))


@app.route('/project/<int:project_id>/full_estimate', methods=['GET', 'POST'])
@login_required
def full_estimate(project_id):
    """Calculate full project estimate (all stages)"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        construction_type = request.form.get('construction_type', 'stone')

        # Delete existing estimates if any
        Estimate.query.filter_by(project_id=project_id).delete()

        # Calculate estimate for each stage
        all_stages = KenyanConstructionEstimator.get_all_stages()

        for stage_name in all_stages:
            result = KenyanConstructionEstimator.estimate_stage_cost(
                project, stage_name, construction_type
            )

            # Save estimate
            estimate = Estimate(
                project_id=project.id,
                user_id=current_user.id,
                stage_name=stage_name,
                construction_type=construction_type,
                material_cost=result['material_cost'],
                labour_cost=result['labour_cost'],
                subtotal=result['subtotal'],
                contingency=result['contingency'],
                total_cost=result['total_cost'],
                duration_days=result['duration_days'],
                details=result,
                created_at=datetime.now()
            )
            db.session.add(estimate)

        db.session.commit()

        flash(f'Full project estimate calculated successfully!', 'success')
        return redirect(url_for('project_estimates', project_id=project_id))

    # GET request - show construction type selection
    construction_types = [
        {'id': 'stone', 'name': 'Stone Masonry'},
        {'id': 'timber', 'name': 'Timber Frame'},
        {'id': 'steel', 'name': 'Steel Frame'},
        {'id': 'container', 'name': 'Shipping Container'},
        {'id': 'rammed_earth', 'name': 'Rammed Earth'}
    ]

    return render_template('full_estimate.html',
                           project=project,
                           construction_types=construction_types)


@app.route('/project/<int:project_id>/add_expense', methods=['GET', 'POST'])
@login_required
def add_expense(project_id):
    """Add actual expense for a project"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        description = request.form.get('description')
        amount = float(request.form.get('amount'))
        expense_date = datetime.strptime(request.form.get('expense_date'), '%Y-%m-%d')

        # Create expense record
        expense = ActualExpense(
            project_id=project_id,
            description=description,
            amount=amount,
            expense_date=expense_date
        )
        db.session.add(expense)

        # Update project actual total
        project.actual_total_cost += amount

        db.session.commit()

        flash('Expense added successfully!', 'success')
        return redirect(url_for('project_detail', project_id=project_id))

    return render_template('add_expense.html', project=project)


@app.route('/project/<int:project_id>/comparison')
@login_required
def cost_comparison(project_id):
    """Compare estimated vs actual costs"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    estimates = Estimate.query.filter_by(project_id=project_id).all()
    expenses = ActualExpense.query.filter_by(project_id=project_id).all()

    # Prepare data for comparison
    stage_names = [e.stage_name for e in estimates]
    estimated_costs = [e.total_cost for e in estimates]
    actual_costs = []

    # For now, actual costs are 0 if no expenses recorded
    for e in estimates:
        stage_expenses = sum(ex.amount for ex in expenses if ex.description and e.stage_name in ex.description)
        actual_costs.append(stage_expenses)

    total_estimated = sum(estimated_costs)
    total_actual = sum(actual_costs)

    return render_template('comparison.html',
                           project=project,
                           stage_names=stage_names,
                           estimated_costs=estimated_costs,
                           actual_costs=actual_costs,
                           total_estimated=total_estimated,
                           total_actual=total_actual)

@app.route('/project/<int:project_id>/generate_report')
@login_required
def generate_report(project_id):
    """Alias for print_report - redirects to print_report"""
    return redirect(url_for('print_report', project_id=project_id))

@app.route('/project/<int:project_id>/estimate_project')
@login_required
def estimate_project(project_id):
    """Redirect to estimate_stage (backward compatibility)"""
    return redirect(url_for('estimate_stage', project_id=project_id))


@app.route('/project/<int:project_id>/print_report')
@login_required
def print_report( project_id ):
    """Generate printable report"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard'))

    estimates = Estimate.query.filter_by(project_id=project_id).order_by(Estimate.created_at).all()
    expenses = ActualExpense.query.filter_by(project_id=project_id).all()

    # Calculate totals from estimates
    total_materials = sum(e.material_cost for e in estimates)
    total_labour = sum(e.labour_cost for e in estimates)
    total_contingency = sum(e.contingency for e in estimates)
    total_estimated = sum(e.total_cost for e in estimates)

    # Calculate actual totals from expenses
    total_actual = sum(e.amount for e in expenses)

    # Calculate variance
    variance = total_actual - total_estimated if total_estimated > 0 else 0
    variance_percentage = (variance / total_estimated * 100) if total_estimated > 0 else 0

    summary = {
        'total_materials': total_materials,
        'total_labour': total_labour,
        'total_contingency': total_contingency,
        'total_estimated': total_estimated,
        'total_actual': total_actual,
        'variance': variance,
        'variance_percentage': variance_percentage
    }

    return render_template('print_report.html',
                           project=project,
                           estimates=estimates,
                           summary=summary,
                           expenses=expenses)

@app.route('/api/project/<int:project_id>/costs')
@login_required
def api_project_costs(project_id):
    """API endpoint for project costs (for charts)"""
    project = Project.query.get_or_404(project_id)

    if project.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    estimates = Estimate.query.filter_by(project_id=project_id).all()

    data = {
        'stages': [e.stage_name for e in estimates],
        'estimated': [e.total_cost for e in estimates],
        'material_costs': [e.material_cost for e in estimates],
        'labour_costs': [e.labour_cost for e in estimates]
    }

    return jsonify(data)


# Initialize database function
def init_db():
    """Initialize database tables"""
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            print("✅ Database tables created/verified successfully!")

            # Check if materials table is empty
            if Material.query.count() == 0:
                print("📦 Adding sample materials...")
                materials = [
                    Material(material_name='6x9 stone', category='Stone', unit='piece', unit_price=55),
                    Material(material_name='9x9 stone', category='Stone', unit='piece', unit_price=75),
                    Material(material_name='Cement', category='Cement', unit='bag', unit_price=750),
                    Material(material_name='Sand (8-ton lorry)', category='Sand', unit='lorry', unit_price=9000),
                    Material(material_name='Ballast (8-ton lorry)', category='Ballast', unit='lorry', unit_price=10000),
                    Material(material_name='D10 Steel', category='Steel', unit='12m bar', unit_price=1000),
                    Material(material_name='D12 Steel', category='Steel', unit='12m bar', unit_price=1200),
                    Material(material_name='D16 Steel', category='Steel', unit='12m bar', unit_price=2200),
                    Material(material_name='Mabati 30 gauge', category='Roofing', unit='sheet', unit_price=800),
                    Material(material_name='Mabati 28 gauge', category='Roofing', unit='sheet', unit_price=1000),
                    Material(material_name='Box profile', category='Roofing', unit='sheet', unit_price=1150),
                    Material(material_name='Floor tiles', category='Finishes', unit='m²', unit_price=950),
                    Material(material_name='Paint (5L)', category='Finishes', unit='tin', unit_price=3000),
                    Material(material_name='Wooden door', category='Finishes', unit='piece', unit_price=7500),
                    Material(material_name='Aluminium window', category='Finishes', unit='m²', unit_price=6000),
                ]

                for material in materials:
                    db.session.add(material)
                db.session.commit()
                print("✅ Sample materials added successfully!")

        except Exception as e:
            print(f"⚠️ Error initializing database: {e}")


# Call init_db when app starts
if __name__ == '__main__':
    init_db()
    print("🚀 Starting the application...")
    print("📱 Open http://localhost:5000 in your browser")
    app.run(debug=True)