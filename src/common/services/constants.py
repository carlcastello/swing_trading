from .datatypes.symbol_settings import (
    Currency,
    Exchange,
    SecurityType,
    SymbolSettings,
)


# Primary ticker and CIK values from data/sec_fundamentals/*/submissions.json.
_SYMBOL_SEC_METADATA = {
    "AARD": ("0001774857", "Aardvark Therapeutics, Inc."),
    "ABCL": ("0001703057", "AbCellera Biologics Inc."),
    "ABSI": ("0001672688", "Absci Corp"),
    "ABVX": ("0001956827", "Abivax S.A."),
    "ACAD": ("0001070494", "ACADIA PHARMACEUTICALS INC"),
    "ACIU": ("0001651625", "AC Immune SA"),
    "ACRS": ("0001557746", "Aclaris Therapeutics, Inc."),
    "ACRV": ("0001781174", "Acrivon Therapeutics, Inc."),
    "ADMA": ("0001368514", "ADMA BIOLOGICS, INC."),
    "AGIO": ("0001439222", "AGIOS PHARMACEUTICALS, INC."),
    "ALLO": ("0001737287", "Allogene Therapeutics, Inc."),
    "ALMS": ("0001847367", "ALUMIS INC."),
    "ALT": ("0001326190", "Altimmune, Inc."),
    "ANNX": ("0001528115", "Annexon, Inc."),
    "ANVS": ("0001477845", "Annovis Bio, Inc."),
    "BEAM": ("0001745999", "Beam Therapeutics Inc."),
    "CGON": ("0001991792", "CG Oncology, Inc."),
    "COGT": ("0001622229", "Cogent Biosciences, Inc."),
    "CRSP": ("0001674416", "CRISPR Therapeutics AG"),
    "EDIT": ("0001650664", "Editas Medicine, Inc."),
    "ERAS": ("0001761918", "Erasca, Inc."),
    "FDMT": ("0001650648", "4D Molecular Therapeutics, Inc."),
    "IMTX": ("0001809196", "Immatics N.V."),
    "IOVA": ("0001425205", "IOVANCE BIOTHERAPEUTICS, INC."),
    "JANX": ("0001817713", "Janux Therapeutics, Inc."),
    "KOD": ("0001468748", "Kodiak Sciences Inc."),
    "KURA": ("0001422143", "Kura Oncology, Inc."),
    "KYMR": ("0001815442", "Kymera Therapeutics, Inc."),
    "NTLA": ("0001652130", "Intellia Therapeutics, Inc."),
    "OCUL": ("0001393434", "OCULAR THERAPEUTIX, INC"),
    "ORKA": ("0000907654", "Oruka Therapeutics, Inc."),
    "PRAX": ("0001689548", "Praxis Precision Medicines, Inc."),
    "RARE": ("0001515673", "Ultragenyx Pharmaceutical Inc."),
    "RYTM": ("0001649904", "RHYTHM PHARMACEUTICALS, INC."),
    "SYRE": ("0001636282", "Spyre Therapeutics, Inc."),
    "TVTX": ("0001438533", "Travere Therapeutics, Inc."),
    "VKTX": ("0001607678", "Viking Therapeutics, Inc."),
    "ZYME": ("0001937653", "Zymeworks Inc."),
}


SYMBOL_SETTINGS = [
    SymbolSettings(
        id=f"{symbol.casefold()}-symbol-settings-uuid",
        symbol=symbol,
        company_name=company_name,
        contract_id=None,
        security_type=SecurityType.STOCK,
        exchange=Exchange.SMART,
        currency=Currency.USD,
        sec_id=sec_id,
    )
    for symbol, (sec_id, company_name) in _SYMBOL_SEC_METADATA.items()
]
