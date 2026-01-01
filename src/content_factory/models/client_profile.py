from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field, HttpUrl

class Brand(BaseModel):
    name: str = Field(min_length=1)
    voice: str = Field(min_length=1)
    language: Literal["en"]


class Business(BaseModel):
    industry: str = Field(min_length=1)
    service_area: str = Field(min_length=1)
    offers: list[str] = Field(min_length=1)
    differentiators: list[str] = Field(default_factory=list)


class Seo(BaseModel):
    primary_topics: list[str] = Field(min_length=1)
    avoid_claims: bool = True


class Publishing(BaseModel):
    canonical_base_url: HttpUrl
    contact_cta: str = Field(min_length=1)


class ClientProfile(BaseModel):
    version: str = Field(min_length=1)
    client_id: str = Field(min_length=1)
    brand: Brand
    business: Business
    seo: Seo
    publishing: Publishing