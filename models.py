from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict


class Offering(BaseModel):
    crse_offer_nbr: str
    careers: list[str]


class Component(BaseModel):
    descr: str
    optional: str


class Attribute(BaseModel):
    crse_attribute: str
    crse_attribute_descr: str
    crse_attribute_value: str
    crse_attribute_value_descr: str


class OpenTerm(BaseModel):
    model_config = ConfigDict(extra="ignore")
    strm: str
    descr: Optional[str] = None
    default_term: Optional[bool] = None


class CourseOffering(BaseModel):
    model_config = ConfigDict(extra="ignore")
    crse_offer_nbr: Optional[int] = None
    subject: Optional[str] = None
    catalog_nbr: Optional[str] = None
    acad_career: Optional[str] = None
    acad_group: Optional[str] = None
    acad_org: Optional[str] = None
    campus: Optional[str] = None
    campus_cd: Optional[str] = None
    req_group: Optional[str] = None
    planner_message: Optional[str] = None
    open_terms: list[OpenTerm] = []
    enrollable_terms: list[OpenTerm] = []


class CourseDetails(BaseModel):
    model_config = ConfigDict(extra="ignore")
    descrlong: Optional[str] = None
    units_minimum: Optional[float] = None
    units_maximum: Optional[float] = None
    units_inc: Optional[float] = None
    grading_basis: Optional[str] = None
    grading_basis_descr: Optional[str] = None
    course_title: Optional[str] = None
    rqmnt_designtn: Optional[str] = None
    effdt: Optional[date] = None
    as_of_date_msg: Optional[str] = None
    components: list[Component] = []
    attributes: list[Attribute] = []
    offerings: list[CourseOffering] = []
