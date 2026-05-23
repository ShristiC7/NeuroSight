"""Initial schema — all NeuroSight AI tables

Revision ID: 001_initial_schema
Revises:
Create Date: 2025-05-22
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSON
import uuid

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --------------------------------------------------------
    # Enums
    # --------------------------------------------------------
    op.execute("""
        CREATE TYPE drowsinesslevel AS ENUM
        ('alert', 'mild', 'moderate', 'severe', 'critical')
    """)
    op.execute("""
        CREATE TYPE emotionstate AS ENUM
        ('calm', 'stressed', 'fatigued', 'energetic', 'anxious')
    """)
    op.execute("""
        CREATE TYPE recommendationtype AS ENUM
        ('take_break', 'stretch', 'hydrate', 'deep_work', 'light_task',
         'sleep', 'exercise', 'meditation', 'eye_rest', 'posture_check')
    """)
    op.execute("""
        CREATE TYPE recommendationpriority AS ENUM
        ('critical', 'high', 'medium', 'low')
    """)

    # --------------------------------------------------------
    # users
    # --------------------------------------------------------
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.Text, nullable=False),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Boolean, default=True, nullable=False),
        sa.Column("is_verified", sa.Boolean, default=False, nullable=False),
        sa.Column("timezone", sa.String(50), default="UTC"),
        sa.Column("preferences", JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # --------------------------------------------------------
    # refresh_tokens
    # --------------------------------------------------------
    op.create_table(
        "refresh_tokens",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.Text, nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_revoked", sa.Boolean, default=False),
        sa.Column("user_agent", sa.String(500), nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])

    # --------------------------------------------------------
    # work_sessions
    # --------------------------------------------------------
    op.create_table(
        "work_sessions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("avg_fatigue_score", sa.Float, default=0.0),
        sa.Column("avg_productivity_score", sa.Float, default=0.0),
        sa.Column("avg_stress_score", sa.Float, default=0.0),
        sa.Column("total_focus_time", sa.Integer, default=0),
        sa.Column("breaks_taken", sa.Integer, default=0),
        sa.Column("total_keystrokes", sa.Integer, default=0),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_work_sessions_user_id_start", "work_sessions", ["user_id", "start_time"])

    # --------------------------------------------------------
    # fatigue_metrics
    # --------------------------------------------------------
    op.create_table(
        "fatigue_metrics",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("blink_rate", sa.Float, nullable=False),
        sa.Column("eye_aspect_ratio", sa.Float, nullable=False),
        sa.Column("mouth_aspect_ratio", sa.Float, nullable=False),
        sa.Column("head_tilt_angle", sa.Float, default=0.0),
        sa.Column("gaze_drift", sa.Float, default=0.0),
        sa.Column("fatigue_score", sa.Float, nullable=False),
        sa.Column("drowsiness_level", sa.Enum("alert", "mild", "moderate", "severe", "critical", name="drowsinesslevel"), nullable=False),
        sa.Column("confidence", sa.Float, default=0.9),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_fatigue_metrics_user_time", "fatigue_metrics", ["user_id", "timestamp"])

    # --------------------------------------------------------
    # voice_stress_metrics
    # --------------------------------------------------------
    op.create_table(
        "voice_stress_metrics",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("pitch_variance", sa.Float, default=0.0),
        sa.Column("speech_energy", sa.Float, default=0.0),
        sa.Column("pause_duration", sa.Float, default=0.0),
        sa.Column("stress_score", sa.Float, nullable=False),
        sa.Column("emotion_state", sa.Enum("calm", "stressed", "fatigued", "energetic", "anxious", name="emotionstate"), nullable=False),
        sa.Column("mfcc_features", JSON, default=list),
        sa.Column("confidence", sa.Float, default=0.75),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_voice_stress_user_time", "voice_stress_metrics", ["user_id", "timestamp"])

    # --------------------------------------------------------
    # behavioral_metrics
    # --------------------------------------------------------
    op.create_table(
        "behavioral_metrics",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("typing_speed", sa.Float, default=0.0),
        sa.Column("typing_rhythm_variance", sa.Float, default=0.0),
        sa.Column("error_rate", sa.Float, default=0.0),
        sa.Column("mouse_movement_entropy", sa.Float, default=0.0),
        sa.Column("mouse_click_rate", sa.Float, default=0.0),
        sa.Column("app_switch_frequency", sa.Float, default=0.0),
        sa.Column("focus_session_duration", sa.Float, default=0.0),
        sa.Column("idle_time", sa.Float, default=0.0),
        sa.Column("behavior_score", sa.Float, nullable=False),
        sa.Column("anomaly_score", sa.Float, default=0.0),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_behavioral_user_time", "behavioral_metrics", ["user_id", "timestamp"])

    # --------------------------------------------------------
    # productivity_predictions
    # --------------------------------------------------------
    op.create_table(
        "productivity_predictions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("productivity_score", sa.Float, nullable=False),
        sa.Column("burnout_probability", sa.Float, nullable=False),
        sa.Column("cognitive_load", sa.Float, default=0.0),
        sa.Column("focus_window_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("focus_window_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("recommended_break_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("predicted_crash_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("confidence", sa.Float, default=0.8),
        sa.Column("feature_importance", JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_productivity_user_time", "productivity_predictions", ["user_id", "timestamp"])

    # --------------------------------------------------------
    # recommendations
    # --------------------------------------------------------
    op.create_table(
        "recommendations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("type", sa.Enum(
            "take_break", "stretch", "hydrate", "deep_work", "light_task",
            "sleep", "exercise", "meditation", "eye_rest", "posture_check",
            name="recommendationtype"
        ), nullable=False),
        sa.Column("priority", sa.Enum("critical", "high", "medium", "low", name="recommendationpriority"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("action_label", sa.String(100), nullable=True),
        sa.Column("action_url", sa.String(500), nullable=True),
        sa.Column("duration_minutes", sa.Integer, nullable=True),
        sa.Column("accepted", sa.Boolean, nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata", JSON, default=dict),
        sa.Column("rl_state_vector", JSON, default=list),
        sa.Column("rl_action_id", sa.Integer, nullable=True),
        sa.Column("reward", sa.Float, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_recommendations_user_time", "recommendations", ["user_id", "timestamp"])

    # --------------------------------------------------------
    # behavioral_embeddings
    # --------------------------------------------------------
    op.create_table(
        "behavioral_embeddings",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_id", UUID(as_uuid=True), sa.ForeignKey("work_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("qdrant_point_id", sa.String(100), nullable=False, unique=True),
        sa.Column("embedding_dim", sa.Integer, default=256),
        sa.Column("metadata", JSON, default=dict),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_behavioral_embeddings_user_id", "behavioral_embeddings", ["user_id"])

    # --------------------------------------------------------
    # TimescaleDB hypertable (if extension available)
    # --------------------------------------------------------
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'timescaledb') THEN
                PERFORM create_hypertable('fatigue_metrics', 'timestamp',
                    chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE);
                PERFORM create_hypertable('voice_stress_metrics', 'timestamp',
                    chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE);
                PERFORM create_hypertable('behavioral_metrics', 'timestamp',
                    chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE);
                PERFORM create_hypertable('productivity_predictions', 'timestamp',
                    chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE);
            END IF;
        END $$;
    """)


def downgrade() -> None:
    op.drop_table("behavioral_embeddings")
    op.drop_table("recommendations")
    op.drop_table("productivity_predictions")
    op.drop_table("behavioral_metrics")
    op.drop_table("voice_stress_metrics")
    op.drop_table("fatigue_metrics")
    op.drop_table("work_sessions")
    op.drop_table("refresh_tokens")
    op.drop_table("users")

    op.execute("DROP TYPE IF EXISTS drowsinesslevel")
    op.execute("DROP TYPE IF EXISTS emotionstate")
    op.execute("DROP TYPE IF EXISTS recommendationtype")
    op.execute("DROP TYPE IF EXISTS recommendationpriority")
