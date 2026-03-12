# database.py
# Database models only - no app imports here

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# User Model
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    company_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    projects = db.relationship('Project', backref='owner', lazy=True, cascade='all, delete-orphan')
    estimates = db.relationship('Estimate', backref='user', lazy=True, cascade='all, delete-orphan')

    def __repr__( self ):
        return f'<User {self.username}>'


# Project Model
class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    project_name = db.Column(db.String(100), nullable=False)
    building_type = db.Column(db.String(50), nullable=False)
    length = db.Column(db.Float, nullable=False)
    width = db.Column(db.Float, nullable=False)
    floors = db.Column(db.Integer, nullable=False, default=1)
    location = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Planning')  # Planning, In Progress, Completed
    estimated_total_cost = db.Column(db.Float, default=0)
    actual_total_cost = db.Column(db.Float, default=0)
    estimated_duration_weeks = db.Column(db.Integer)

    # Relationships
    stages = db.relationship('Stage', backref='project', lazy=True, cascade='all, delete-orphan')
    materials = db.relationship('ProjectMaterial', backref='project', lazy=True, cascade='all, delete-orphan')
    labour_costs = db.relationship('LabourCost', backref='project', lazy=True, cascade='all, delete-orphan')
    transport_costs = db.relationship('TransportCost', backref='project', lazy=True, cascade='all, delete-orphan')
    schedule = db.relationship('ProjectSchedule', backref='project', lazy=True, cascade='all, delete-orphan')
    actual_expenses = db.relationship('ActualExpense', backref='project', lazy=True, cascade='all, delete-orphan')
    estimates = db.relationship('Estimate', backref='project', lazy=True, cascade='all, delete-orphan')

    def floor_area( self ):
        return self.length * self.width * self.floors

    def __repr__( self ):
        return f'<Project {self.project_name}>'


# Construction Stage Model
class Stage(db.Model):
    __tablename__ = 'stages'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_name = db.Column(db.String(50), nullable=False)
    estimated_cost = db.Column(db.Float, default=0)
    actual_cost = db.Column(db.Float, default=0)
    status = db.Column(db.String(20), default='Pending')  # Pending, In Progress, Completed
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)

    # Relationships
    estimates = db.relationship('Estimate', backref='stage', lazy=True)

    def __repr__( self ):
        return f'<Stage {self.stage_name} for Project {self.project_id}>'


# Materials Catalog
class Material(db.Model):
    __tablename__ = 'materials'

    id = db.Column(db.Integer, primary_key=True)
    material_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Stone, Cement, Sand, Ballast, Steel, Roofing, Finishes
    unit = db.Column(db.String(20), nullable=False)  # piece, bag, lorry, length, sqm, litre
    unit_price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))

    # Relationships
    project_materials = db.relationship('ProjectMaterial', backref='material', lazy=True)

    def __repr__( self ):
        return f'<Material {self.material_name}>'


# Project Materials (Junction table with quantity)
class ProjectMaterial(db.Model):
    __tablename__ = 'project_materials'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=True)
    quantity = db.Column(db.Float, nullable=False)
    estimated_price = db.Column(db.Float, nullable=False)
    actual_price = db.Column(db.Float, default=0)

    def __repr__( self ):
        return f'<ProjectMaterial {self.id}>'


# Labour Cost Model
class LabourCost(db.Model):
    __tablename__ = 'labour_costs'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=True)
    labour_type = db.Column(db.String(100), nullable=False)  # Foundation Labour, Walling Labour, etc.
    estimated_hours = db.Column(db.Float)
    estimated_cost = db.Column(db.Float, nullable=False)
    actual_cost = db.Column(db.Float, default=0)

    def __repr__( self ):
        return f'<LabourCost {self.labour_type}>'


# Transport Cost Model
class TransportCost(db.Model):
    __tablename__ = 'transport_costs'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=True)
    material_type = db.Column(db.String(100), nullable=False)
    trips = db.Column(db.Integer, nullable=False)
    cost_per_trip = db.Column(db.Float, nullable=False)
    estimated_cost = db.Column(db.Float, nullable=False)
    actual_cost = db.Column(db.Float, default=0)

    def __repr__( self ):
        return f'<TransportCost {self.material_type}>'


# Project Schedule
class ProjectSchedule(db.Model):
    __tablename__ = 'project_schedule'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=False)
    planned_start = db.Column(db.DateTime, nullable=False)
    planned_end = db.Column(db.DateTime, nullable=False)
    actual_start = db.Column(db.DateTime)
    actual_end = db.Column(db.DateTime)
    duration_weeks = db.Column(db.Integer)

    def __repr__( self ):
        return f'<ProjectSchedule Stage {self.stage_id}>'


# Actual Expenses
class ActualExpense(db.Model):
    __tablename__ = 'actual_expenses'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=True)
    expense_type = db.Column(db.String(50), nullable=False)  # Material, Labour, Transport
    description = db.Column(db.String(200))
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__( self ):
        return f'<ActualExpense {self.id}>'


# NEW: Estimate Model - for storing calculation results
class Estimate(db.Model):
    __tablename__ = 'estimates'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('stages.id'), nullable=True)

    # Estimate details
    stage_name = db.Column(db.String(50), nullable=False)
    construction_type = db.Column(db.String(50), nullable=False)

    # Cost breakdown
    material_cost = db.Column(db.Float, nullable=False, default=0)
    labour_cost = db.Column(db.Float, nullable=False, default=0)
    subtotal = db.Column(db.Float, nullable=False, default=0)
    contingency = db.Column(db.Float, nullable=False, default=0)
    total_cost = db.Column(db.Float, nullable=False, default=0)

    # Timeline
    duration_days = db.Column(db.Integer, default=0)

    # Store the full calculation details as JSON
    details = db.Column(db.JSON, nullable=False)

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__( self ):
        return f'<Estimate {self.stage_name} - KES {self.total_cost:,.0f}>'