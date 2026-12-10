from datetime import date
import pandas as pd
from sqlalchemy import (Date, ForeignKey, Index, String, create_engine, event, func, select, text)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

PATH = "/Users/khaliskodat/Desktop/IPSSI/M1/KBO"
TAILLE_ECHANTILLON = 20_000
TAILLE_LOT = 500_000

engine = create_engine("sqlite:///kbo_echantillon.db")

@event.listens_for(engine, "connect")
def activer_fk(dbapi_connection, connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys = ON")


class Base(DeclarativeBase):
    pass


class Enterprise(Base):
    __tablename__ = "enterprise"
    enterprise_number: Mapped[str] = mapped_column(String(12), primary_key=True)
    status: Mapped[str] = mapped_column(String(2))
    juridical_situation: Mapped[str] = mapped_column(String(3))
    type_of_enterprise: Mapped[str] = mapped_column(String(1))
    juridical_form: Mapped[str | None] = mapped_column(String(3))
    juridical_form_cac: Mapped[str | None] = mapped_column(String(3))
    start_date: Mapped[date] = mapped_column(Date)


class Establishment(Base):
    __tablename__ = "establishment"
    establishment_number: Mapped[str] = mapped_column(String(13), primary_key=True)
    start_date: Mapped[date] = mapped_column(Date)
    enterprise_number: Mapped[str] = mapped_column(
        String(12), ForeignKey("enterprise.enterprise_number"))


class Branch(Base):
    __tablename__ = "branch"
    branch_number: Mapped[str] = mapped_column(String(13), primary_key=True)
    start_date: Mapped[date] = mapped_column(Date)
    enterprise_number: Mapped[str] = mapped_column(
        String(12), ForeignKey("enterprise.enterprise_number"))


class Address(Base):
    __tablename__ = "address"
    entity_number: Mapped[str] = mapped_column(String(13), primary_key=True)
    type_of_address: Mapped[str] = mapped_column(String(4))
    country_nl: Mapped[str | None] = mapped_column(String(40))
    country_fr: Mapped[str | None] = mapped_column(String(40))
    zip_code: Mapped[str | None] = mapped_column(String(10))
    municipality_nl: Mapped[str | None] = mapped_column(String(50))
    municipality_fr: Mapped[str | None] = mapped_column(String(50))
    street_nl: Mapped[str | None] = mapped_column(String(100))
    street_fr: Mapped[str | None] = mapped_column(String(100))
    house_number: Mapped[str | None] = mapped_column(String(11))
    box: Mapped[str | None] = mapped_column(String(10))
    extra_address_info: Mapped[str | None] = mapped_column(String(40))
    date_striking_off: Mapped[date | None] = mapped_column(Date)


class Denomination(Base):
    __tablename__ = "denomination"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(String(13))
    language: Mapped[str] = mapped_column(String(1))
    type_of_denomination: Mapped[str] = mapped_column(String(3))
    denomination: Mapped[str] = mapped_column(String(200))


class Contact(Base):
    __tablename__ = "contact"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(String(13))
    entity_contact: Mapped[str] = mapped_column(String(3))
    contact_type: Mapped[str] = mapped_column(String(5))
    value: Mapped[str] = mapped_column(String(300))


class Code(Base):
    __tablename__ = "code"
    category: Mapped[str] = mapped_column(String(30), primary_key=True)
    code: Mapped[str] = mapped_column(String(7), primary_key=True)
    language: Mapped[str] = mapped_column(String(2), primary_key=True)
    description: Mapped[str] = mapped_column(String(200))


class Activity(Base):
    __tablename__ = "activity"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(String(13))
    activity_group: Mapped[str] = mapped_column(String(3))
    nace_version: Mapped[str] = mapped_column(String(4))
    nace_code: Mapped[str] = mapped_column(String(7))
    classification: Mapped[str] = mapped_column(String(4))


COLONNES = {
    "enterprise": {"EnterpriseNumber": "enterprise_number", "Status": "status",
                   "JuridicalSituation": "juridical_situation",
                   "TypeOfEnterprise": "type_of_enterprise",
                   "JuridicalForm": "juridical_form",
                   "JuridicalFormCAC": "juridical_form_cac",
                   "StartDate": "start_date"},
    "establishment": {"EstablishmentNumber": "establishment_number",
                      "StartDate": "start_date",
                      "EnterpriseNumber": "enterprise_number"},
    "branch": {"Id": "branch_number", "StartDate": "start_date",
               "EnterpriseNumber": "enterprise_number"},
    "address": {"EntityNumber": "entity_number", "TypeOfAddress": "type_of_address",
                "CountryNL": "country_nl", "CountryFR": "country_fr",
                "Zipcode": "zip_code", "MunicipalityNL": "municipality_nl",
                "MunicipalityFR": "municipality_fr", "StreetNL": "street_nl",
                "StreetFR": "street_fr", "HouseNumber": "house_number",
                "Box": "box", "ExtraAddressInfo": "extra_address_info",
                "DateStrikingOff": "date_striking_off"},
    "denomination": {"EntityNumber": "entity_number", "Language": "language",
                     "TypeOfDenomination": "type_of_denomination",
                     "Denomination": "denomination"},
    "contact": {"EntityNumber": "entity_number", "EntityContact": "entity_contact",
                "ContactType": "contact_type", "Value": "value"},
    "code": {"Category": "category", "Code": "code", "Language": "language",
             "Description": "description"},
    "activity": {"EntityNumber": "entity_number", "ActivityGroup": "activity_group",
                 "NaceVersion": "nace_version", "NaceCode": "nace_code",
                 "Classification": "classification"},
}


def lire(nom):
    return pd.read_csv(f"{PATH}/{nom}.csv", dtype=str)


def preparer(df, nom):
    df = df.rename(columns=COLONNES[nom])
    for col in ("start_date", "date_striking_off"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], format="%d-%m-%Y").dt.date
    return df


def inserer(df, nom):
    with engine.begin() as conn:
        df.to_sql(nom, conn, if_exists="append", index=False, chunksize=10_000)
    print(f"{nom} : {len(df)} lignes")


def charger():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    enterprise = lire("enterprise")
    if TAILLE_ECHANTILLON:
        enterprise = enterprise.sample(n=TAILLE_ECHANTILLON, random_state=42)
    numeros_ent = set(enterprise["EnterpriseNumber"])

    establishment = lire("establishment")
    establishment = establishment[establishment["EnterpriseNumber"].isin(numeros_ent)]
    branch = lire("branch")
    branch = branch[branch["EnterpriseNumber"].isin(numeros_ent)]
    entites = numeros_ent | set(establishment["EstablishmentNumber"]) | set(branch["Id"])

    inserer(preparer(enterprise, "enterprise"), "enterprise")
    inserer(preparer(establishment, "establishment"), "establishment")
    inserer(preparer(branch, "branch"), "branch")
    inserer(preparer(lire("code"), "code"), "code")
    for nom in ("address", "denomination", "contact"):
        df = lire(nom)
        inserer(preparer(df[df["EntityNumber"].isin(entites)], nom), nom)

    total = 0
    for lot in pd.read_csv(f"{PATH}/activity.csv", dtype=str, chunksize=TAILLE_LOT):
        lot = preparer(lot[lot["EntityNumber"].isin(entites)], "activity")
        with engine.begin() as conn:
            lot.to_sql("activity", conn, if_exists="append", index=False)
        total += len(lot)
    print(f"activity : {total} lignes")


# Question 1
def question_1():
    stmt = (
        select(Enterprise.enterprise_number, Denomination.denomination)
        .join(Address, Address.entity_number == Enterprise.enterprise_number)
        .outerjoin(Denomination,
                   (Denomination.entity_number == Enterprise.enterprise_number)
                   & (Denomination.type_of_denomination == "001")
                   & (Denomination.language == "1"))
        .where(Address.type_of_address == "REGO",
               func.upper(Address.municipality_fr) == "BRUXELLES")
        .order_by(Enterprise.enterprise_number)
    )
    with Session(engine) as session:
        return session.execute(stmt).all()


# Question 2
def question_2():
    limite = (pd.Timestamp.today() - pd.DateOffset(years=100)).date()
    tel_entreprise = select(Contact.entity_number).where(Contact.contact_type == "TEL")
    tel_etablissement = (
        select(Establishment.enterprise_number)
        .join(Contact, Contact.entity_number == Establishment.establishment_number)
        .where(Contact.contact_type == "TEL")
    )
    stmt = (
        select(Enterprise.enterprise_number, Enterprise.start_date)
        .where(Enterprise.status == "AC",
               Enterprise.start_date < limite,
               Enterprise.enterprise_number.not_in(tel_entreprise),
               Enterprise.enterprise_number.not_in(tel_etablissement))
        .order_by(Enterprise.start_date)
    )
    with Session(engine) as session:
        return session.execute(stmt).all()


# Question 3
def question_3():
    nb = func.count(Establishment.establishment_number).label("nb_etablissements")
    stmt = (
        select(Establishment.enterprise_number, nb)
        .group_by(Establishment.enterprise_number)
        .order_by(nb.desc(), Establishment.enterprise_number)
        .limit(10)
    )
    with Session(engine) as session:
        return session.execute(stmt).all()


# Question 4
def question_4():
    forme = func.coalesce(Code.description, "Sans forme juridique").label("forme_juridique")
    nb = func.count(Enterprise.enterprise_number).label("nb_entreprises")
    stmt = (
        select(forme, nb)
        .outerjoin(Code,
                   (Code.category == "JuridicalForm")
                   & (Code.code == Enterprise.juridical_form)
                   & (Code.language == "FR"))
        .where(Enterprise.status == "AC")
        .group_by(forme)
        .order_by(nb.desc())
    )
    with Session(engine) as session:
        return session.execute(stmt).all()


# Question 5
def code_restauration():
    stmt = select(Code.code).where(Code.category == "Nace2025",
                                   Code.language == "FR",
                                   Code.description == "Restauration à service complet")
    with Session(engine) as session:
        return session.scalar(stmt)


def requete_question_5():
    return (
        select(Enterprise.enterprise_number)
        .join(Activity, Activity.entity_number == Enterprise.enterprise_number)
        .where(Activity.classification == "MAIN",
               Activity.nace_version == "2025",
               Activity.nace_code == code_restauration())
        .distinct()
        .order_by(Enterprise.enterprise_number)
    )


def question_5():
    with Session(engine) as session:
        return session.scalars(requete_question_5()).all()


# Question 6
def plan_question_5():
    sql = str(requete_question_5().compile(engine, compile_kwargs={"literal_binds": True}))
    with engine.connect() as conn:
        return [ligne[-1] for ligne in conn.execute(text("EXPLAIN QUERY PLAN " + sql))]


def question_6():
    index = Index("ix_activity_nace_code", Activity.nace_code)
    index.drop(engine, checkfirst=True)
    avant = plan_question_5()
    index.create(engine)
    apres = plan_question_5()
    return avant, apres

if __name__ == "__main__":
    charger()
    print(question_1())
    print(question_2())
    print(question_3())
    print(question_4())
    print(question_5())
    print(question_6())