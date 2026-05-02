from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from starlette.responses import RedirectResponse
import jwt

from .config import settings
from .models.user import User, UserRole
from .models.regulation import Regulation, RegulationCategory
from .models.pipeline import Pipeline, PipelineType
from .models.land_usage import LandUsageRestriction
from .models.site import Site
from .models.job import ProcessingJob


class AdminAuth(AuthenticationBackend):
    """Only ADMIN role users can access the panel."""

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("admin_token")
        if not token:
            return False
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload.get("role") == UserRole.ADMIN.value
        except Exception:
            return False

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")
        
        from .database import AsyncSessionLocal
        from .models.user import User, UserRole
        from .auth import verify_password, create_access_token
        from sqlalchemy import select
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(User).where(User.email == username))
            user = result.scalar_one_or_none()
            if user and verify_password(password, user.hashed_password) and user.role == UserRole.ADMIN:
                token = create_access_token(str(user.id), user.role.value)
                request.session["admin_token"] = token
                return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True


# ── Model views ───────────────────────────────────────────────────────────────

class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-users"
    column_list = [User.full_name, User.email, User.role, User.is_active, User.created_at]
    column_searchable_list = [User.email, User.full_name]
    column_sortable_list = [User.created_at, User.role]
    column_default_sort = (User.created_at, True)
    form_excluded_columns = [User.hashed_password, User.jobs, User.sites]


class RegulationCategoryAdmin(ModelView, model=RegulationCategory):
    name = "Regulation Category"
    name_plural = "Regulation Categories"
    icon = "fa-solid fa-tags"
    column_list = [RegulationCategory.name, RegulationCategory.description, RegulationCategory.is_active]
    column_searchable_list = [RegulationCategory.name]


class RegulationAdmin(ModelView, model=Regulation):
    name = "Regulation"
    name_plural = "Regulations"
    icon = "fa-solid fa-scale-balanced"
    column_list = [
        Regulation.code, Regulation.title, Regulation.scope,
        Regulation.authority, Regulation.is_active, Regulation.created_at
    ]
    column_searchable_list = [Regulation.code, Regulation.title, Regulation.authority]
    column_sortable_list = [Regulation.code, Regulation.created_at, Regulation.is_active]
    column_filters = [Regulation.scope, Regulation.is_active]
    column_default_sort = (Regulation.created_at, True)
    form_excluded_columns = [Regulation.category]


class PipelineTypeAdmin(ModelView, model=PipelineType):
    name = "Pipeline Type"
    name_plural = "Pipeline Types"
    icon = "fa-solid fa-pipe-section"
    column_list = [
        PipelineType.code, PipelineType.name, PipelineType.is_public,
        PipelineType.min_buffer_zone_m, PipelineType.cad_layer_name, PipelineType.is_active
    ]
    column_searchable_list = [PipelineType.code, PipelineType.name]
    form_excluded_columns = [PipelineType.pipelines]


class PipelineAdmin(ModelView, model=Pipeline):
    name = "Pipeline"
    name_plural = "Pipelines"
    icon = "fa-solid fa-water"
    column_list = [Pipeline.reference_id, Pipeline.owning_authority, Pipeline.depth_m, Pipeline.is_active]
    column_searchable_list = [Pipeline.reference_id, Pipeline.owning_authority]


class LandUsageAdmin(ModelView, model=LandUsageRestriction):
    name = "Land Usage Restriction"
    name_plural = "Land Usage Restrictions"
    icon = "fa-solid fa-map"
    column_list = [
        LandUsageRestriction.code, LandUsageRestriction.name,
        LandUsageRestriction.authority, LandUsageRestriction.is_active
    ]
    column_searchable_list = [LandUsageRestriction.code, LandUsageRestriction.name]


class SiteAdmin(ModelView, model=Site):
    name = "Site"
    name_plural = "Sites"
    icon = "fa-solid fa-location-dot"
    column_list = [Site.name, Site.district, Site.taluk, Site.survey_number, Site.status, Site.created_at]
    column_searchable_list = [Site.name, Site.survey_number]
    column_sortable_list = [Site.created_at, Site.status]


class JobAdmin(ModelView, model=ProcessingJob):
    name = "Processing Job"
    name_plural = "Processing Jobs"
    icon = "fa-solid fa-gears"
    column_list = [ProcessingJob.status, ProcessingJob.progress_percent, ProcessingJob.processing_time_sec, ProcessingJob.created_at]
    column_sortable_list = [ProcessingJob.created_at]
    column_default_sort = (ProcessingJob.created_at, True)
    can_create = False  # Jobs created only by system


def setup_admin(app, engine):
    """Call this from main.py to mount the admin panel."""
    authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY)
    admin = Admin(
        app,
        engine,
        authentication_backend=authentication_backend,
        title="CAD Automation Admin",
        base_url="/admin",
    )
    admin.add_view(UserAdmin)
    admin.add_view(RegulationCategoryAdmin)
    admin.add_view(RegulationAdmin)
    admin.add_view(PipelineTypeAdmin)
    admin.add_view(PipelineAdmin)
    admin.add_view(LandUsageAdmin)
    admin.add_view(SiteAdmin)
    admin.add_view(JobAdmin)
    return admin
