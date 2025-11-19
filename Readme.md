# RepairPro - Repair Shop Management System

## Overview
RepairPro is a comprehensive repair shop management platform built with Django. It centralizes operations for repair businesses by providing integrated tools for ticketing, inventory management, customer relationship management (CRM), invoicing, and scheduling.

## Project Status
**Current Phase:** MVP Development - Core Features
**Last Updated:** November 14, 2025

## Technology Stack

### Backend
- Python 3.x
- Django 5.2.8
- Django REST Framework 3.16.1
- PostgreSQL
- Pillow for image handling

### Frontend
- HTML5, CSS3
- Bootstrap 5.3
- Vanilla JavaScript
- Bootstrap Icons

## Project Structure

```
repairpro/
├── core/              # User authentication, dashboard, core functionality
├── customers/         # Customer management (CRM)
├── tickets/           # Repair ticket lifecycle management
├── inventory/         # Inventory tracking and management
├── invoices/          # Invoice generation and payment processing
├── templates/         # HTML templates (Bootstrap 5)
├── static/           # Static assets (CSS, JS, images)
├── media/            # User-uploaded content (ticket photos)
└── repairpro/        # Django project settings
```

## Pushing this project to GitHub

If you want me to prepare the repository locally and push to your GitHub repo, follow these steps on your machine.

1) Install Git for Windows (if not already installed):

PowerShell (recommended):
```powershell
winget install --id Git.Git -e --source winget
# or with Chocolatey:
# choco install git.install -y
```

2) Run the provided helper script to initialize, commit, and push. You can supply your remote URL (HTTPS or SSH) and optional user info:

```powershell
# Example (replace URL):
.\scripts\push_to_github.ps1 -RemoteUrl 'https://github.com/andy911-creator/repairhhp.git' -Branch 'main' -CommitMessage 'Initial commit from workspace' -UserName 'Your Name' -UserEmail 'you@example.com'
```

Notes:
- For HTTPS pushes, use a GitHub Personal Access Token (PAT) when prompted for a password.
- For SSH pushes, make sure your SSH key is added to your GitHub account and the agent is running.

If you want, I can also generate the exact git commands you should run interactively (instead of using the helper script). Tell me which authentication method you prefer (HTTPS + PAT or SSH) and I will produce step-by-step commands.


## Core Features (MVP)

### 1. User Authentication & Roles
- Custom User model with role-based permissions
- Roles: Admin, Manager, Technician, Front Desk
- Login/logout functionality
- Role-specific dashboard access

### 2. Customer Management (CRM)
- Customer profiles with contact information
- Address and notes tracking
- Search functionality
- Repair history linked to tickets

### 3. Repair Ticket Management
- Complete ticket lifecycle: Intake → Diagnosis → Awaiting Parts → In Progress → Ready → Delivered → Closed
- Priority levels: Low, Normal, High, Urgent
- Auto-generated ticket numbers (TKT-000001 format)
- Device information tracking
- Technician assignment
- Photo uploads for device documentation
- Parts and labor tracking with cost snapshots
- Status workflow management

### 4. Inventory Management
- SKU-based inventory tracking
- Stock levels and low-stock alerts
- Unit cost and selling price management
- Category and supplier information
- Automatic stock status indicators

### 5. Invoice & Payment Processing
- Auto-generated invoices from completed tickets
- Invoice numbers (INV-000001 format)
- Tax calculation and discount support
- Multiple payment methods: Cash, Card, Check, Bank Transfer
- Balance tracking and payment history
- One-to-one relationship with tickets

### 6. Dashboard
- Active tickets count
- Customer count
- Low stock alerts
- Recent tickets overview
- Quick action buttons

## Database Models

### Core Models
- **User**: Custom user with role field extending AbstractUser
- **Customer**: Customer profiles with contact info
- **Ticket**: Repair jobs with status tracking
- **TicketPart**: Bridge table for ticket-inventory relationships
- **TicketLabor**: Labor entries with hourly rates
- **TicketAttachment**: Photo uploads for tickets
- **InventoryItem**: Product/part inventory
- **Invoice**: Financial records linked to tickets
- **Payment**: Payment transactions

## Key Model Relationships
- Ticket → Customer (FK)
- Ticket → User (assigned technician, FK)
- TicketPart: Ticket ↔ InventoryItem (many-to-many through)
- TicketLabor → Ticket (FK)
- Invoice → Ticket (OneToOne)
- Payment → Invoice (FK)

## Access & Credentials

### Admin Panel
URL: http://localhost:5000/admin/
Create superuser with: `python manage.py createsuperuser`

### Dashboard
URL: http://localhost:5000/

## Development Commands

```bash
# Run development server
python manage.py runserver 0.0.0.0:5000

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic
```

## Recent Changes
- 2025-11-14: Initial project setup and MVP completion
  - Created Django project structure with 5 apps (core, customers, tickets, inventory, invoices)
  - Configured PostgreSQL database
  - Created all core models (User, Customer, Ticket, Inventory, Invoice, Payment, Appointment)
  - Implemented production-ready NumberSequence for thread-safe ID generation
  - Set up admin interface with enhanced displays, inlines, and filters
  - Created dashboard with Bootstrap 5 UI showing metrics and recent tickets
  - Configured authentication and role-based access (Admin, Manager, Technician, Front Desk)
  - Set up media file handling for photo uploads
  - Added appointment scheduling with overlap validation
  - Verified all features working with PostgreSQL backend

## Next Phase Features
- Customer self-service portal
- Technician mobile-responsive interface
- Advanced reporting and analytics
- Automated notifications (SMS/Email via Twilio/SendGrid)
- Payment gateway integration (Stripe)
- Multi-location support
- Appointment scheduling with calendar view
- GPS tracking for field service

## Architecture Notes
- AUTH_USER_MODEL set to 'core.User' for custom user roles
- Media files stored in /media/ directory
- Static files in /static/ directory
- Templates use Bootstrap 5 for responsive design
- PostgreSQL database with proper indexes for performance
- Auto-incrementing ticket and invoice numbers
- Cost snapshots preserve pricing at transaction time

## User Preferences
- Clean, professional repair shop aesthetic
- Role-based access control enforced throughout
- Mobile-responsive design using Bootstrap 5
- Minimal learning curve for non-technical staff

## Security Considerations
- CSRF protection enabled
- Password hashing via Django's default (PBKDF2)
- Role-based permissions
- Login required for all protected views
- Media files properly segregated

## Implementation Status

### ✅ Completed (MVP)
- [x] Project setup with Django 5.2.8 + PostgreSQL
- [x] User authentication with role-based permissions
- [x] Customer management (admin interface)
- [x] Ticket lifecycle management (7 status states)
- [x] Parts and labor tracking
- [x] Inventory management with stock tracking
- [x] Invoice generation from tickets
- [x] Payment recording (multiple methods)
- [x] Appointment scheduling with conflict prevention
- [x] Dashboard with metrics
- [x] Admin panel fully configured
- [x] Photo upload capability
- [x] Thread-safe sequential numbering (TKT-000001, INV-000001)

### 🚀 Future Enhancements
- [ ] Custom CRUD views for customers, tickets, inventory (currently using Django admin)
- [ ] Advanced search and filtering on dashboard
- [ ] Customer self-service portal
- [ ] Technician mobile-responsive interface
- [ ] Automated SMS/email notifications (Twilio/SendGrid integration)
- [ ] Stripe payment gateway integration
- [ ] Calendar view for appointments
- [ ] Advanced reporting and analytics
- [ ] Multi-location support
- [ ] Export functionality (PDF invoices, Excel reports)
