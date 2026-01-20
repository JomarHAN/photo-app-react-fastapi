# Build and Run with Docker Compose
  ## Generate a secure SECRET_KEY (If no existing token)
        python -c "import secrets; print(secrets.token_urlsafe(32))"

    ### Copy the output and add to .env
    ### SECRET_KEY=the-generated-key-here

  ## First of all, run the local Docker before doing below
  ## Verify Docker is running:
        docker ps
  ## Build and start services
        docker-compose up --build

  ## Or run in detached mode (run in background)
        docker-compose up -d --build

  ## Verify containers are running
        docker-compose ps

  ## View all services
        docker-compose logs -f

  ## View specific services
        docker-compose logs -f api
        docker-compose logs -f db

  ## Access the API
        http://localhost:8000/docs


# Database Migration (First Time Setup)
  ## Install Alembic (if not installed)
        pip install alembic

  ## Enter the api container 
        docker-compose exec api bash

  ## Inside container
        alembic init alembic

  ## Exit container
        exit

  
# Configure Alembic
  ## Update alembic/env.py
    # Import your models
    from app.database import Base
    from app.models import User, Post, Comment  # Import all models
    from app.config import get_settings

    # Get settings
    settings = get_settings()

    # Set database URL from settings
    config.set_main_option('sqlalchemy.url', settings.database_url)

    # Set target metadata
    target_metadata = Base.metadata


# Create initial migration
  ## Inside container
    docker-compose exec api alembic revision --autogenerate -m "Initial migration"
  ## Apply migration
    docker-compose exec api alembic upgrade head


# Testing with PostgreSQL
  ## Access PostgreSQL directly:
    docker-compose exec db psql -U photoapp -d photoapp_db
  ## Inside psql:
    \dt  # List tables
    \d users  # Describe users table
    SELECT * FROM users;
    \q  # Quit