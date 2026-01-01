"""
Data models for managing study and create projects.
"""
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field
import json


class ProjectType(str, Enum):
    STUDY = "study"
    CREATE = "create"


class Cadence(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Project(BaseModel):
    """Represents a study or create project."""
    name: str
    type: ProjectType
    description: str
    cadence: Cadence
    last_worked: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)
    status: ProjectStatus = ProjectStatus.ACTIVE
    priority: int = Field(default=1, ge=1, le=5)  # 1 is highest priority
    notes: str = ""
    
    def days_since_last_work(self) -> Optional[int]:
        """Calculate days since last worked on this project."""
        if self.last_worked is None:
            return None
        return (datetime.now() - self.last_worked).days
    
    def is_overdue(self) -> bool:
        """Check if project is overdue based on cadence."""
        if self.last_worked is None:
            return True
        
        days_since = self.days_since_last_work()
        if days_since is None:
            return True
            
        cadence_days = {
            Cadence.DAILY: 1,
            Cadence.WEEKLY: 7,
            Cadence.BIWEEKLY: 14,
            Cadence.MONTHLY: 30,
        }
        
        return days_since >= cadence_days[self.cadence]
    
    def urgency_score(self) -> float:
        """Calculate urgency score for prioritization."""
        if self.status != ProjectStatus.ACTIVE:
            return 0.0
        
        # Base score from priority (1-5, inverted so 1 is highest)
        priority_score = (6 - self.priority) * 20
        
        # Add urgency based on overdue time
        days_since = self.days_since_last_work()
        if days_since is None:
            days_since = 999  # New projects get high urgency
        
        cadence_days = {
            Cadence.DAILY: 1,
            Cadence.WEEKLY: 7,
            Cadence.BIWEEKLY: 14,
            Cadence.MONTHLY: 30,
        }
        
        expected_days = cadence_days[self.cadence]
        overdue_ratio = days_since / expected_days
        urgency_score = priority_score + (overdue_ratio * 30)
        
        return urgency_score


class ProjectManager:
    """Manages loading and saving projects."""
    
    def __init__(self, projects_file: Path = Path("projects.json")):
        self.projects_file = projects_file
        
    def load_projects(self) -> List[Project]:
        """Load projects from JSON file."""
        if not self.projects_file.exists():
            return []
        
        with open(self.projects_file, 'r') as f:
            data = json.load(f)
            return [Project(**project) for project in data]
    
    def save_projects(self, projects: List[Project]):
        """Save projects to JSON file."""
        with open(self.projects_file, 'w') as f:
            data = [project.model_dump(mode='json') for project in projects]
            json.dump(data, f, indent=2, default=str)
    
    def add_project(self, project: Project):
        """Add a new project."""
        projects = self.load_projects()
        projects.append(project)
        self.save_projects(projects)
    
    def update_project(self, name: str, **kwargs):
        """Update a project by name."""
        projects = self.load_projects()
        for project in projects:
            if project.name == name:
                for key, value in kwargs.items():
                    setattr(project, key, value)
                break
        self.save_projects(projects)
    
    def mark_worked(self, name: str):
        """Mark a project as worked on today."""
        self.update_project(name, last_worked=datetime.now())
    
    def get_sorted_projects(self) -> List[Project]:
        """Get projects sorted by urgency score."""
        projects = self.load_projects()
        active_projects = [p for p in projects if p.status == ProjectStatus.ACTIVE]
        return sorted(active_projects, key=lambda p: p.urgency_score(), reverse=True)
