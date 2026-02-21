from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDString


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(UUIDString(), primary_key=True, default=lambda: str(uuid.uuid4()))
    target_role: Mapped[str] = mapped_column(String(255), nullable=False)
    input_type: Mapped[str] = mapped_column(Enum("text", "json", name="input_type"), nullable=False)
    profile_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=False), default=lambda: dt.datetime.utcnow(), nullable=False
    )
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)

    extracted_profile = relationship("ExtractedProfile", back_populates="analysis", uselist=False)
    scores = relationship("Score", back_populates="analysis", uselist=False)
    recommendations = relationship("Recommendation", back_populates="analysis")
    rewrites = relationship("Rewrite", back_populates="analysis", uselist=False)


class ExtractedProfile(Base):
    __tablename__ = "extracted_profiles"

    id: Mapped[str] = mapped_column(UUIDString(), primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id: Mapped[str] = mapped_column(
        UUIDString(), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False
    )

    headline: Mapped[str] = mapped_column(Text, nullable=False)
    about: Mapped[str] = mapped_column(Text, nullable=False)
    experiences: Mapped[list[dict]] = mapped_column(JSON, nullable=False)
    projects: Mapped[list[dict]] = mapped_column(JSON, nullable=False)
    skills: Mapped[list[str]] = mapped_column(JSON, nullable=False)

    analysis = relationship("Analysis", back_populates="extracted_profile")


class Score(Base):
    __tablename__ = "scores"

    id: Mapped[str] = mapped_column(UUIDString(), primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id: Mapped[str] = mapped_column(
        UUIDString(), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False
    )

    clarity_score: Mapped[int] = mapped_column(nullable=False)
    consistency_score: Mapped[int] = mapped_column(nullable=False)
    searchability_score: Mapped[int] = mapped_column(nullable=False)
    credibility_score: Mapped[int] = mapped_column(nullable=False)

    breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)

    analysis = relationship("Analysis", back_populates="scores")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[str] = mapped_column(UUIDString(), primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id: Mapped[str] = mapped_column(
        UUIDString(), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    fix: Mapped[str] = mapped_column(Text, nullable=False)
    example: Mapped[str] = mapped_column(Text, nullable=False)

    analysis = relationship("Analysis", back_populates="recommendations")


class Rewrite(Base):
    __tablename__ = "rewrites"

    id: Mapped[str] = mapped_column(UUIDString(), primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id: Mapped[str] = mapped_column(
        UUIDString(), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False
    )

    headline_variants: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    about_variant: Mapped[str] = mapped_column(Text, nullable=False)
    experience_bullets: Mapped[list[str]] = mapped_column(JSON, nullable=False)

    analysis = relationship("Analysis", back_populates="rewrites")
