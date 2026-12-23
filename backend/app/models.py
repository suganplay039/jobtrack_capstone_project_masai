from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    city = Column(String(60), nullable=False)

    applications = relationship("Application", back_populates="company")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    role = Column(String(120), nullable=False)
    status = Column(String(20), nullable=False, default="applied")
    applied_on = Column(Date, nullable=False)
    salary_lpa = Column(Float, nullable=True)
    notes = Column(String(500), nullable=False, default="")

    company = relationship("Company", back_populates="applications")
