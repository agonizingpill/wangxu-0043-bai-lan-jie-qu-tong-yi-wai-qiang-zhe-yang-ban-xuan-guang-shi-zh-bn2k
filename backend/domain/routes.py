"""Facade survey, prediction and physical test route groups."""
from fastapi import APIRouter
from domain import catalog_routes,field_routes,pilot_routes

router=APIRouter()
for module in (catalog_routes,pilot_routes,field_routes):
    router.include_router(module.router)
