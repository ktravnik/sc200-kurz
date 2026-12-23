#!/usr/bin/env python3
"""Generátor cvičných logů fiktivní firmy Zelená kancelář s.r.o.

Spuštění:  python3 labs/data/generate.py

Vše je smyšlené. Adresy jsou z dokumentačních rozsahů (RFC 5737) a z 10.0.0.0/8,
domény končí na .example. Seed je pevný, takže každé spuštění dá stejná data.
Názvy a typy sloupců se při běhu kontrolují proti research/schema.json.
"""
import csv
import hashlib
import json
import random
import uuid
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parents[1] / "research" / "schema.json"
MAX_ROWS = 900
MAX_JSON_BYTES = 350_000

rng = random.Random(20261102)

DOMAIN = "zelenakancelar.example"
DAYS = (2, 3, 4, 5)

# --------------------------------------------------------------------------
# Definice tabulek: (sloupec, typ). První sloupec je vždy čas.
# --------------------------------------------------------------------------
TABLES = {
    "EmailEvents": [
        ("Timestamp", "datetime"), ("NetworkMessageId", "string"),
        ("SenderFromAddress", "string"), ("SenderFromDomain", "string"),
        ("SenderIPv4", "string"), ("RecipientEmailAddress", "string"),
        ("Subject", "string"), ("EmailDirection", "string"),
        ("DeliveryAction", "string"), ("DeliveryLocation", "string"),
        ("ThreatTypes", "string"), ("UrlCount", "int"), ("AttachmentCount", "int"),
    ],
    "UrlClickEvents": [
        ("Timestamp", "datetime"), ("Url", "string"), ("ActionType", "string"),
        ("AccountUpn", "string"), ("Workload", "string"),
        ("NetworkMessageId", "string"), ("IPAddress", "string"),
        ("IsClickedThrough", "bool"), ("ThreatTypes", "string"),
    ],
    "SigninLogs": [
        ("TimeGenerated", "datetime"), ("UserPrincipalName", "string"),
        ("UserDisplayName", "string"), ("IPAddress", "string"),
        ("Location", "string"), ("AppDisplayName", "string"),
        ("ClientAppUsed", "string"), ("ResultType", "string"),
        ("ResultDescription", "string"), ("ConditionalAccessStatus", "string"),
        ("AuthenticationRequirement", "string"), ("RiskLevelDuringSignIn", "string"),
        ("DeviceDetail", "dynamic"), ("LocationDetails", "dynamic"),
    ],
    "DeviceProcessEvents": [
        ("Timestamp", "datetime"), ("DeviceId", "string"), ("DeviceName", "string"),
        ("ActionType", "string"), ("FileName", "string"), ("FolderPath", "string"),
        ("ProcessCommandLine", "string"), ("ProcessId", "long"),
        ("AccountName", "string"), ("AccountUpn", "string"),
        ("InitiatingProcessFileName", "string"),
        ("InitiatingProcessCommandLine", "string"),
        ("InitiatingProcessParentFileName", "string"),
    ],
    "DeviceNetworkEvents": [
        ("Timestamp", "datetime"), ("DeviceId", "string"), ("DeviceName", "string"),
        ("ActionType", "string"), ("RemoteIP", "string"), ("RemotePort", "int"),
        ("RemoteUrl", "string"), ("LocalIP", "string"), ("Protocol", "string"),
        ("RemoteIPType", "string"), ("InitiatingProcessFileName", "string"),
        ("InitiatingProcessCommandLine", "string"),
        ("InitiatingProcessAccountName", "string"),
    ],
    "DeviceLogonEvents": [
        ("Timestamp", "datetime"), ("DeviceId", "string"), ("DeviceName", "string"),
        ("ActionType", "string"), ("LogonType", "string"),
        ("AccountDomain", "string"), ("AccountName", "string"),
        ("RemoteIP", "string"), ("RemoteDeviceName", "string"),
        ("IsLocalAdmin", "bool"), ("FailureReason", "string"), ("LogonId", "long"),
    ],
    "DeviceFileEvents": [
        ("Timestamp", "datetime"), ("DeviceId", "string"), ("DeviceName", "string"),
        ("ActionType", "string"), ("FileName", "string"), ("FolderPath", "string"),
        ("FileSize", "long"), ("SHA1", "string"),
        ("InitiatingProcessFileName", "string"),
        ("InitiatingProcessAccountName", "string"), ("FileOriginUrl", "string"),
    ],
    "OfficeActivity": [
        ("TimeGenerated", "datetime"), ("RecordType", "string"),
        ("Operation", "string"), ("OfficeWorkload", "string"),
        ("UserId", "string"), ("ClientIP", "string"), ("ResultStatus", "string"),
        ("OfficeObjectId", "string"), ("SourceFileName", "string"),
        ("Parameters", "string"), ("UserAgent", "string"),
    ],
    "CloudAppEvents": [
        ("Timestamp", "datetime"), ("ActionType", "string"),
        ("Application", "string"), ("AccountObjectId", "string"),
        ("AccountDisplayName", "string"), ("AccountType", "string"),
        ("IPAddress", "string"), ("CountryCode", "string"), ("City", "string"),
        ("UserAgent", "string"), ("ObjectName", "string"),
        ("ActivityType", "string"), ("IsAdminOperation", "bool"),
        ("RawEventData", "dynamic"),
    ],
    "SecurityEvent": [
        ("TimeGenerated", "datetime"), ("Computer", "string"), ("EventID", "int"),
        ("Activity", "string"), ("Account", "string"), ("AccountType", "string"),
        ("TargetUserName", "string"), ("IpAddress", "string"),
        ("WorkstationName", "string"), ("LogonType", "int"),
        ("Status", "string"), ("SubStatus", "string"),
    ],
    "Syslog": [
        ("TimeGenerated", "datetime"), ("Computer", "string"), ("HostIP", "string"),
        ("Facility", "string"), ("SeverityLevel", "string"),
        ("ProcessName", "string"), ("ProcessID", "int"), ("SyslogMessage", "string"),
    ],
    "CommonSecurityLog": [
        ("TimeGenerated", "datetime"), ("DeviceVendor", "string"),
        ("DeviceProduct", "string"), ("DeviceAction", "string"),
        ("SourceIP", "string"), ("SourcePort", "int"), ("DestinationIP", "string"),
        ("DestinationPort", "int"), ("Protocol", "string"),
        ("ApplicationProtocol", "string"), ("SentBytes", "long"),
        ("ReceivedBytes", "long"), ("Activity", "string"), ("LogSeverity", "string"),
    ],
    "MicrosoftGraphActivityLogs": [
        ("TimeGenerated", "datetime"), ("RequestId", "string"),
        ("RequestMethod", "string"), ("RequestUri", "string"),
        ("ApiVersion", "string"), ("ResponseStatusCode", "int"),
        ("ResponseSizeBytes", "int"), ("DurationMs", "int"), ("UserId", "string"),
        ("AppId", "string"), ("IPAddress", "string"), ("UserAgent", "string"),
        ("Scopes", "string"),
    ],
    "ThreatIntelIndicators": [
        ("TimeGenerated", "datetime"), ("Id", "string"), ("ObservableKey", "string"),
        ("ObservableValue", "string"), ("Pattern", "string"), ("Confidence", "int"),
        ("IsActive", "bool"), ("ValidFrom", "datetime"), ("ValidUntil", "datetime"),
        ("SourceSystem", "string"), ("Tags", "string"), ("Data", "dynamic"),
    ],
    "AlertInfo": [
        ("Timestamp", "datetime"), ("AlertId", "string"), ("Title", "string"),
        ("Category", "string"), ("Severity", "string"), ("ServiceSource", "string"),
        ("DetectionSource", "string"), ("AttackTechniques", "string"),
    ],
    "AlertEvidence": [
        ("Timestamp", "datetime"), ("AlertId", "string"), ("Title", "string"),
        ("Severity", "string"), ("ServiceSource", "string"),
        ("EntityType", "string"), ("EvidenceRole", "string"),
        ("DeviceName", "string"), ("AccountUpn", "string"), ("RemoteIP", "string"),
        ("RemoteUrl", "string"), ("FileName", "string"),
        ("ProcessCommandLine", "string"), ("NetworkMessageId", "string"),
    ],
}

DESCRIPTIONS = {
    "EmailEvents": "Doručené, odeslané a zablokované e-maily (Defender XDR).",
    "UrlClickEvents": "Kliknutí na odkazy kontrolovaná službou Safe Links (Defender XDR).",
    "SigninLogs": "Interaktivní přihlášení uživatelů do Microsoft Entra ID (Sentinel).",
    "DeviceProcessEvents": "Spuštěné procesy na zařízeních (Defender XDR).",
    "DeviceNetworkEvents": "Síťová spojení ze zařízení (Defender XDR).",
    "DeviceLogonEvents": "Přihlášení k zařízením (Defender XDR).",
    "DeviceFileEvents": "Vytvoření a změny souborů na zařízeních (Defender XDR).",
    "OfficeActivity": "Auditní log Exchange Online a SharePointu (Sentinel).",
    "CloudAppEvents": "Aktivity v cloudových aplikacích (Defender XDR).",
    "SecurityEvent": "Log zabezpečení Windows ze serverů (Sentinel).",
    "Syslog": "Zprávy z linuxového webového serveru (Sentinel).",
    "CommonSecurityLog": "Záznamy firewallu ve formátu CEF (Sentinel).",
    "MicrosoftGraphActivityLogs": "Volání Microsoft Graph API (Sentinel).",
    "ThreatIntelIndicators": "Indikátory z threat intelligence (Sentinel).",
    "AlertInfo": "Hlavičky výstrah (Defender XDR).",
    "AlertEvidence": "Entity a důkazy k výstrahám, spojují se přes AlertId (Defender XDR).",
}

ROWS = {name: [] for name in TABLES}
ATTACK = Counter()
TIMELINE = []


def add(table, attack=False, **values):
    """Přidá řádek. Neznámý sloupec je chyba, chybějící string je prázdný text."""
    columns = TABLES[table]
    unknown = set(values) - {name for name, _ in columns}
    if unknown:
        raise KeyError(f"{table}: neznámé sloupce {sorted(unknown)}")
    ROWS[table].append(
        [values.get(name, "" if kind == "string" else None) for name, kind in columns]
    )
    if attack:
        ATTACK[table] += 1


def story(when, text, table):
    TIMELINE.append((when, text, table))


# --------------------------------------------------------------------------
# Pomůcky
# --------------------------------------------------------------------------
def at(day, clock):
    """at(3, "08:41") nebo at(3, "08:41:07") -> čas v listopadu 2026 (UTC)."""
    parts = [int(p) for p in clock.split(":")] + [0]
    return datetime(2026, 11, day, parts[0], parts[1], parts[2])


def work_time(day=None):
    """Náhodný čas v běžné pracovní době (06:30 až 16:00 UTC)."""
    day = day or rng.choice(DAYS)
    return datetime(2026, 11, day) + timedelta(seconds=rng.randrange(23400, 57600))


def any_time(day=None):
    day = day or rng.choice(DAYS)
    return datetime(2026, 11, day) + timedelta(seconds=rng.randrange(0, 86400))


def plus(when, seconds):
    return when + timedelta(seconds=seconds)


def guid():
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def stable_guid(text):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, text))


def digest(text, length=40):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length]


# --------------------------------------------------------------------------
# Firma
# --------------------------------------------------------------------------
class User:
    def __init__(self, number, login, name, city):
        self.login = login
        self.name = name
        self.city = city
        self.upn = f"{login}@{DOMAIN}"
        self.oid = stable_guid(self.upn)
        self.device = f"zk-nb-{number:02d}.{DOMAIN}"
        self.ip = f"10.20.1.{10 + number}"
        self.home_ip = f"198.51.100.{100 + number}"
        self.office_ip = "192.0.2.10" if city == "Praha" else "192.0.2.20"


USERS = [
    User(i + 1, *row)
    for i, row in enumerate([
        ("jana.mala", "Jana Malá", "Praha"),
        ("petr.svoboda", "Petr Svoboda", "Praha"),
        ("tomas.kral", "Tomáš Král", "Praha"),
        ("eva.novotna", "Eva Novotná", "Brno"),
        ("martin.dvorak", "Martin Dvořák", "Praha"),
        ("ondrej.benes", "Ondřej Beneš", "Praha"),
        ("lucie.horakova", "Lucie Horáková", "Praha"),
        ("katerina.vesela", "Kateřina Veselá", "Brno"),
        ("jakub.prochazka", "Jakub Procházka", "Praha"),
        ("michal.urban", "Michal Urban", "Praha"),
        ("tereza.pokorna", "Tereza Pokorná", "Brno"),
        ("filip.marek", "Filip Marek", "Praha"),
        ("alena.kucerova", "Alena Kučerová", "Praha"),
        ("david.jelinek", "David Jelínek", "Brno"),
        ("hana.ruzickova", "Hana Růžičková", "Praha"),
        ("radek.fiala", "Radek Fiala", "Praha"),
    ])
]
BY_LOGIN = {u.login: u for u in USERS}
ADMIN = BY_LOGIN["ondrej.benes"]
VICTIM_MAIL = BY_LOGIN["tomas.kral"]
VICTIM_PC = BY_LOGIN["lucie.horakova"]

FILE_SERVER = f"zk-srv-file01.{DOMAIN}"
DC_SERVER = f"zk-srv-dc01.{DOMAIN}"
FILE_SERVER_IP = "10.20.0.10"
DC_SERVER_IP = "10.20.0.5"
LINUX_IP = "10.20.0.20"
LINUX_PUBLIC_IP = "192.0.2.30"

SPRAY_IP = "203.0.113.77"
FOREIGN_IP = "198.51.100.23"
PHISH_SENDER_IP = "198.51.100.66"
C2_IP = "203.0.113.145"
PHISH_DOMAIN = "zelena-kancelar.example"
PHISH_URL = f"https://dokumenty.{PHISH_DOMAIN}/faktura-2026-1187"

UA_EDGE = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edg/130.0"
UA_SCRIPT = "python-requests/2.32"
# Záměrně neplatný text místo skutečného zakódovaného příkazu.
FAKE_ENCODED = "ZASTUPNY-TEXT-CVICNY-ZAZNAM-NENI-TO-KOD"
BAD_PASSWORD = (
    "Invalid username or password or Invalid on-premise username or password."
)


def device_id(name):
    return digest("device:" + name, 16)


# --------------------------------------------------------------------------
# Stavební kameny řádků
# --------------------------------------------------------------------------
def signin(when, upn, name, ip, country, city, app, client, result, text="",
           mfa=False, risk="none", device="", system="Windows 11",
           browser="Edge 130.0", attack=False):
    detail = {"operatingSystem": system, "browser": browser}
    if device:
        detail["displayName"] = device
        detail["isCompliant"] = True
    add("SigninLogs", attack,
        TimeGenerated=when, UserPrincipalName=upn, UserDisplayName=name,
        IPAddress=ip, Location=country, AppDisplayName=app, ClientAppUsed=client,
        ResultType=result, ResultDescription=text,
        ConditionalAccessStatus="success" if result == "0" and mfa else "notApplied",
        AuthenticationRequirement=(
            "multiFactorAuthentication" if mfa else "singleFactorAuthentication"),
        RiskLevelDuringSignIn=risk, DeviceDetail=detail,
        LocationDetails={"city": city, "countryOrRegion": country})


def process(when, device, account, upn, name, folder, command, parent,
            parent_command, grandparent, attack=False):
    add("DeviceProcessEvents", attack,
        Timestamp=when, DeviceId=device_id(device), DeviceName=device,
        ActionType="ProcessCreated", FileName=name, FolderPath=folder + "\\" + name,
        ProcessCommandLine=command, ProcessId=rng.randrange(1000, 30000),
        AccountName=account, AccountUpn=upn, InitiatingProcessFileName=parent,
        InitiatingProcessCommandLine=parent_command,
        InitiatingProcessParentFileName=grandparent)


def network(when, device, local_ip, account, remote_ip, port, url, program,
            command, attack=False):
    add("DeviceNetworkEvents", attack,
        Timestamp=when, DeviceId=device_id(device), DeviceName=device,
        ActionType="ConnectionSuccess", RemoteIP=remote_ip, RemotePort=port,
        RemoteUrl=url, LocalIP=local_ip, Protocol="Tcp",
        RemoteIPType="Private" if remote_ip.startswith("10.") else "Public",
        InitiatingProcessFileName=program, InitiatingProcessCommandLine=command,
        InitiatingProcessAccountName=account)


def logon(when, device, account, kind, success, remote_ip="", remote_device="",
          local_admin=False, attack=False):
    add("DeviceLogonEvents", attack,
        Timestamp=when, DeviceId=device_id(device), DeviceName=device,
        ActionType="LogonSuccess" if success else "LogonFailed", LogonType=kind,
        AccountDomain="zelenakancelar", AccountName=account, RemoteIP=remote_ip,
        RemoteDeviceName=remote_device, IsLocalAdmin=local_admin,
        FailureReason="" if success else "InvalidUserNameOrPassword",
        LogonId=rng.randrange(100000, 9999999))


def file_event(when, device, account, action, name, folder, size, program,
               origin="", attack=False):
    add("DeviceFileEvents", attack,
        Timestamp=when, DeviceId=device_id(device), DeviceName=device,
        ActionType=action, FileName=name, FolderPath=folder + "\\" + name,
        FileSize=size, SHA1=digest(f"{device}{name}{size}"),
        InitiatingProcessFileName=program, InitiatingProcessAccountName=account,
        FileOriginUrl=origin)


EVENT_NAMES = {
    4624: "4624 - An account was successfully logged on.",
    4625: "4625 - An account failed to log on.",
    4634: "4634 - An account was logged off.",
    4672: "4672 - Special privileges assigned to new logon.",
}


def security_event(when, computer, event_id, account, ip="", workstation="",
                   logon_type=None, attack=False):
    failed = event_id == 4625
    add("SecurityEvent", attack,
        TimeGenerated=when, Computer=computer, EventID=event_id,
        Activity=EVENT_NAMES[event_id], Account="ZELENAKANCELAR\\" + account,
        AccountType="Machine" if account.endswith("$") else "User",
        TargetUserName=account, IpAddress=ip, WorkstationName=workstation,
        LogonType=logon_type, Status="0xc000006d" if failed else "",
        SubStatus="0xc000006a" if failed else "")


def syslog(when, program, pid, message, facility="daemon", level="info",
           attack=False):
    add("Syslog", attack,
        TimeGenerated=when, Computer="zk-lnx-web01", HostIP=LINUX_IP,
        Facility=facility, SeverityLevel=level, ProcessName=program,
        ProcessID=pid, SyslogMessage=message)


def firewall(when, action, src, dst, port, app, sent, received, activity,
             severity="1", protocol="TCP", attack=False):
    add("CommonSecurityLog", attack,
        TimeGenerated=when, DeviceVendor="Cvicny Vyrobce", DeviceProduct="ZK-Firewall",
        DeviceAction=action, SourceIP=src, SourcePort=rng.randrange(1024, 65000),
        DestinationIP=dst, DestinationPort=port, Protocol=protocol,
        ApplicationProtocol=app, SentBytes=sent, ReceivedBytes=received,
        Activity=activity, LogSeverity=severity)


# --------------------------------------------------------------------------
# Běžný provoz
# --------------------------------------------------------------------------
def noise_signins():
    apps = ["Office 365 Exchange Online", "Microsoft Teams", "SharePoint Online",
            "Microsoft Office"]
    for _ in range(105):
        user = rng.choice(USERS)
        at_home = rng.random() < 0.25
        roll = rng.random()
        result, text = "0", ""
        if roll > 0.96:
            result, text = "50074", "Strong Authentication is required."
        elif roll > 0.90:
            result, text = "50126", BAD_PASSWORD
        mobile = rng.random() < 0.2
        signin(work_time(), user.upn, user.name,
               user.home_ip if at_home else user.office_ip, "CZ", user.city,
               "Azure Portal" if user is ADMIN else rng.choice(apps),
               "Mobile Apps and Desktop clients" if mobile else "Browser",
               result, text, mfa=at_home or result == "50074",
               device="" if mobile else user.device.split(".")[0].upper(),
               system="Ios 18" if mobile else "Windows 11",
               browser="Mobile Safari" if mobile else "Edge 130.0")
    # Ohlášená služební cesta: cizina sama o sobě není útok.
    traveller = BY_LOGIN["michal.urban"]
    for day, clock in ((3, "07:55"), (3, "17:20"), (4, "08:05")):
        signin(at(day, clock), traveller.upn, traveller.name, "192.0.2.88", "DE",
               "Berlin", "Microsoft Teams", "Browser", "0", mfa=True,
               device=traveller.device.split(".")[0].upper())


NOISE_LINKS = []


def noise_emails():
    partners = ["papirnictvi-lipa.example", "nabytek-jasan.example",
                "ucetni-servis.example", "doprava-sever.example"]
    subjects = ["Objednávka kancelářských židlí", "Potvrzení termínu dodání",
                "Podklady k poradě", "Cenová nabídka na papír", "Dotaz k reklamaci",
                "Zápis z porady", "Měsíční přehled zakázek", "Změna kontaktní osoby"]
    for _ in range(67):
        when = work_time()
        user = rng.choice(USERS)
        partner = rng.choice(partners)
        direction = rng.choices(["Inbound", "Outbound", "Intra-org"], [5, 3, 3])[0]
        sender, recipient, ip = f"info@{partner}", user.upn, f"192.0.2.{rng.randrange(120, 124)}"
        if direction == "Outbound":
            sender, recipient, ip = user.upn, f"info@{partner}", "192.0.2.11"
        elif direction == "Intra-org":
            other = rng.choice([u for u in USERS if u is not user])
            sender, ip = other.upn, "192.0.2.11"
        message, urls = guid(), rng.choice([0, 0, 1, 1, 2])
        add("EmailEvents", Timestamp=when, NetworkMessageId=message,
            SenderFromAddress=sender, SenderFromDomain=sender.split("@")[1],
            SenderIPv4=ip, RecipientEmailAddress=recipient,
            Subject=rng.choice(subjects), EmailDirection=direction,
            DeliveryAction="Delivered",
            DeliveryLocation="External" if direction == "Outbound" else "Inbox/folder",
            ThreatTypes="", UrlCount=urls, AttachmentCount=rng.choice([0, 0, 0, 1]))
        if direction != "Outbound" and urls:
            host = "intranet." + DOMAIN if direction == "Intra-org" else "www." + partner
            NOISE_LINKS.append((when, message, user, f"https://{host}/dokument/{rng.randrange(100, 999)}"))
    for day in (2, 4, 5):
        add("EmailEvents", Timestamp=work_time(day), NetworkMessageId=guid(),
            SenderFromAddress="akce@slevy-zdarma.example",
            SenderFromDomain="slevy-zdarma.example", SenderIPv4="198.51.100.201",
            RecipientEmailAddress=rng.choice(USERS).upn,
            Subject="Poslední šance na slevu", EmailDirection="Inbound",
            DeliveryAction="Junked", DeliveryLocation="Junk folder",
            ThreatTypes="Spam", UrlCount=3, AttachmentCount=0)


def noise_clicks():
    for when, message, user, url in NOISE_LINKS[:18]:
        add("UrlClickEvents", Timestamp=plus(when, rng.randrange(60, 5400)), Url=url,
            ActionType="ClickAllowed", AccountUpn=user.upn,
            Workload=rng.choice(["Email", "Email", "Teams"]), NetworkMessageId=message,
            IPAddress=user.office_ip, IsClickedThrough=False, ThreatTypes="")


def noise_processes():
    office = "C:\\Program Files\\Microsoft Office\\root\\Office16"
    system = "C:\\Windows\\System32"
    shell = system + "\\WindowsPowerShell\\v1.0"
    kinds = [
        ("winword.exe", office, '"WINWORD.EXE" /n "nabidka.docx"', "explorer.exe", "explorer.exe", "userinit.exe"),
        ("excel.exe", office, '"EXCEL.EXE" "prehled.xlsx"', "explorer.exe", "explorer.exe", "userinit.exe"),
        ("outlook.exe", office, '"OUTLOOK.EXE"', "explorer.exe", "explorer.exe", "userinit.exe"),
        ("msedge.exe", "C:\\Program Files (x86)\\Microsoft\\Edge\\Application", '"msedge.exe" --profile-directory=Default', "explorer.exe", "explorer.exe", "userinit.exe"),
        ("splwow64.exe", "C:\\Windows", "splwow64.exe 8192", "winword.exe", '"WINWORD.EXE" /n "nabidka.docx"', "explorer.exe"),
        ("svchost.exe", system, "svchost.exe -k netsvcs -p", "services.exe", "services.exe", "wininit.exe"),
        ("notepad.exe", system, "notepad.exe poznamky.txt", "explorer.exe", "explorer.exe", "userinit.exe"),
    ]
    for _ in range(70):
        user = rng.choice(USERS)
        name, folder, command, parent, parent_command, grand = rng.choice(kinds)
        as_system = name == "svchost.exe"
        process(work_time(), user.device, "system" if as_system else user.login,
                "" if as_system else user.upn, name, folder, command, parent,
                parent_command, grand)
    for day in DAYS:
        process(at(day, f"0{rng.randrange(7, 9)}:{rng.randrange(10, 59)}"), ADMIN.device,
                ADMIN.login, ADMIN.upn, "powershell.exe", shell,
                "powershell.exe -File C:\\Sprava\\kontrola-disku.ps1", "cmd.exe",
                "cmd.exe", "explorer.exe")
    # Správa zařízení také používá kódované příkazy, rozhoduje rodičovský proces.
    for user in (USERS[4], USERS[10], USERS[13], USERS[15]):
        process(at(rng.choice(DAYS), f"05:{rng.randrange(10, 59)}"), user.device, "system", "",
                "powershell.exe", shell,
                "powershell.exe -NoProfile -EncodedCommand ZASTUPNY-TEXT-SPRAVA-ZARIZENI",
                "zk-sprava.exe", "zk-sprava.exe --inventura", "services.exe")


def noise_network():
    targets = [
        ("192.0.2.140", 443, "outlook.office365.com", "outlook.exe", '"OUTLOOK.EXE"'),
        ("192.0.2.141", 443, "teams.microsoft.com", "ms-teams.exe", "ms-teams.exe"),
        ("192.0.2.142", 443, "www.papirnictvi-lipa.example", "msedge.exe", '"msedge.exe" --profile-directory=Default'),
        ("192.0.2.143", 443, "www.pocasi.example", "msedge.exe", '"msedge.exe" --profile-directory=Default'),
        (FILE_SERVER_IP, 445, "", "explorer.exe", "explorer.exe"),
        (DC_SERVER_IP, 88, "", "lsass.exe", "lsass.exe"),
    ]
    for _ in range(60):
        user = rng.choice(USERS)
        remote, port, url, program, command = rng.choice(targets)
        network(work_time(), user.device, user.ip,
                "system" if program == "lsass.exe" else user.login,
                remote, port, url, program, command)
    for day in (2, 5):
        network(at(day, f"09:{rng.randrange(10, 59)}"), ADMIN.device, ADMIN.ip, ADMIN.login,
                FILE_SERVER_IP, 3389, "", "mstsc.exe", "mstsc.exe /v:zk-srv-file01")


def noise_logons():
    for _ in range(32):
        user = rng.choice(USERS)
        ok = rng.random() > 0.08
        logon(work_time(), user.device, user.login,
              rng.choice(["Interactive", "Interactive", "CachedInteractive"]), ok)
    for day in (2, 5):
        logon(at(day, f"09:{rng.randrange(10, 59)}"), FILE_SERVER, ADMIN.login,
              "RemoteInteractive", True, ADMIN.ip, "zk-nb-06", local_admin=True)
    for day in (3, 4):
        logon(at(day, "01:00:05"), FILE_SERVER, "svc-zaloha", "Service", True)


def noise_files():
    names = ["nabidka.docx", "prehled.xlsx", "porada.pptx", "objednavka.pdf",
             "poznamky.txt", "cenik.xlsx"]
    programs = {"docx": "winword.exe", "xlsx": "excel.exe", "pptx": "powerpnt.exe",
                "pdf": "msedge.exe", "txt": "notepad.exe"}
    for _ in range(36):
        user = rng.choice(USERS)
        name = rng.choice(names)
        extension = name.split(".")[1]
        folder = "Downloads" if extension == "pdf" else "Documents"
        file_event(work_time(), user.device, user.login,
                   rng.choice(["FileCreated", "FileModified", "FileRenamed"]), name,
                   f"C:\\Users\\{user.login}\\{folder}", rng.randrange(8_000, 900_000),
                   programs[extension],
                   "https://www.nabytek-jasan.example/objednavka.pdf" if extension == "pdf" else "")


def sharepoint_url(folder, name):
    return f"https://zelenakancelar.sharepoint.example/sites/{folder}/{name}"


def noise_office():
    names = ["cenik-2026.xlsx", "smlouva-najem.docx", "porada-listopad.pptx",
             "sablona-nabidky.docx", "plan-dovolenych.xlsx"]
    for _ in range(40):
        user = rng.choice(USERS)
        if rng.random() < 0.7:
            name = rng.choice(names)
            add("OfficeActivity", TimeGenerated=work_time(),
                RecordType="SharePointFileOperation",
                Operation=rng.choices(["FileAccessed", "FileModified", "FileDownloaded"], [6, 3, 2])[0],
                OfficeWorkload="SharePoint", UserId=user.upn, ClientIP=user.office_ip,
                OfficeObjectId=sharepoint_url("spolecne", name), SourceFileName=name,
                UserAgent=UA_EDGE)
        else:
            add("OfficeActivity", TimeGenerated=work_time(),
                RecordType="ExchangeItemAggregated", Operation="MailItemsAccessed",
                OfficeWorkload="Exchange", UserId=user.upn, ClientIP=user.office_ip,
                ResultStatus="Succeeded", UserAgent="Client=OutlookService")
    # Neškodné pravidlo, aby samotný název operace nestačil.
    hana = BY_LOGIN["hana.ruzickova"]
    add("OfficeActivity", TimeGenerated=at(4, "09:22:10"), RecordType="ExchangeAdmin",
        Operation="New-InboxRule", OfficeWorkload="Exchange", UserId=hana.upn,
        ClientIP=hana.office_ip, ResultStatus="True", OfficeObjectId="Newslettery",
        Parameters=json.dumps([
            {"Name": "Name", "Value": "Newslettery"},
            {"Name": "From", "Value": "novinky@papirnictvi-lipa.example"},
            {"Name": "MoveToFolder", "Value": "Newslettery"}], ensure_ascii=False),
        UserAgent=UA_EDGE)


def cloud_app(when, user, action, application, ip, country, city, agent, obj,
              activity, raw, attack=False):
    add("CloudAppEvents", attack, Timestamp=when, ActionType=action,
        Application=application, AccountObjectId=user.oid, AccountDisplayName=user.name,
        AccountType="Regular", IPAddress=ip, CountryCode=country, City=city,
        UserAgent=agent, ObjectName=obj, ActivityType=activity,
        IsAdminOperation=False, RawEventData=raw)


def noise_cloud_apps():
    for _ in range(22):
        user = rng.choice(USERS)
        action, application, obj, activity = rng.choice([
            ("FileAccessed", "Microsoft SharePoint Online", "cenik-2026.xlsx", "View"),
            ("FileModified", "Microsoft SharePoint Online", "plan-dovolenych.xlsx", "Edit"),
            ("MessageSent", "Microsoft Teams", "Obecné", "Create"),
            ("MailItemsAccessed", "Microsoft Exchange Online", "Inbox", "Basic"),
        ])
        cloud_app(work_time(), user, action, application, user.office_ip, "CZ",
                  user.city, UA_EDGE, obj, activity,
                  {"Operation": action, "UserId": user.upn})


def noise_security_events():
    dc, file_server = "ZK-SRV-DC01", "ZK-SRV-FILE01"
    for _ in range(66):
        user = rng.choice(USERS)
        station = user.device.split(".")[0].upper()
        event_id = rng.choices([4624, 4634, 4672], [6, 4, 1])[0]
        if event_id == 4672:
            security_event(any_time(), dc, 4672, ADMIN.login)
        elif rng.random() < 0.3:
            security_event(any_time(), dc, event_id, station + "$", user.ip, "", 3)
        else:
            security_event(work_time(), rng.choice([dc, file_server]), event_id,
                           user.login, user.ip, station, 3)
    for index in (1, 4, 8, 11, 14, 12):
        user = USERS[index]
        security_event(work_time(), dc, 4625, user.login, user.ip,
                       user.device.split(".")[0].upper(), 3)


def noise_syslog():
    for _ in range(36):
        kind = rng.randrange(4)
        pid = rng.randrange(700, 32000)
        if kind == 0:
            syslog(any_time(), "CRON", pid, "(root) CMD (/usr/local/bin/zaloha-webu.sh)", "cron")
        elif kind == 1:
            syslog(any_time(), "systemd", 1, "Started Daily apt download activities.")
        elif kind == 2:
            syslog(any_time(), "nginx", pid, "signal process started", level="notice")
        else:
            syslog(any_time(), "systemd-resolved", 612, "Clock change detected. Flushing caches.")
    for day in DAYS:
        syslog(at(day, f"08:{rng.randrange(10, 59)}"), "sshd", rng.randrange(700, 32000),
               "Accepted publickey for spravce from 10.20.1.16 port 50122 ssh2: ED25519", "auth")


def noise_firewall():
    for _ in range(40):
        user = rng.choice(USERS)
        port, app = rng.choice([(443, "ssl"), (443, "ssl"), (443, "ssl"), (53, "dns"), (80, "http")])
        firewall(work_time(), "allow", user.ip, f"192.0.2.{rng.randrange(140, 144)}", port, app,
                 rng.randrange(500, 90_000), rng.randrange(2_000, 900_000),
                 "Traffic allowed", protocol="UDP" if port == 53 else "TCP")
    for _ in range(12):
        firewall(any_time(), "deny", f"198.51.100.{rng.randrange(210, 250)}",
                 LINUX_PUBLIC_IP, rng.choice([23, 445, 8080]), "unknown", 60, 0,
                 "Traffic denied", "3")


def graph_call(when, uri, user, app, ip, agent, size, scopes, attack=False):
    add("MicrosoftGraphActivityLogs", attack, TimeGenerated=when, RequestId=guid(),
        RequestMethod="GET", RequestUri="https://graph.microsoft.com/v1.0/" + uri,
        ApiVersion="v1.0", ResponseStatusCode=200, ResponseSizeBytes=size,
        DurationMs=rng.randrange(20, 900), UserId=user.oid, AppId=stable_guid(app),
        IPAddress=ip, UserAgent=agent, Scopes=scopes)


def noise_graph():
    for _ in range(22):
        user = rng.choice(USERS)
        uri, app = rng.choice([("me", "teams"), ("me/messages?$top=25", "outlook"),
                               ("me/calendarView", "outlook"), ("me/drive/recent", "office"),
                               ("me/photo/$value", "teams")])
        graph_call(work_time(), uri, user, app, user.office_ip, UA_EDGE,
                   rng.randrange(400, 40_000), "User.Read Mail.Read")


def indicator(when, key, value, confidence, active, name, tags, until, attack=False):
    add("ThreatIntelIndicators", attack, TimeGenerated=when,
        Id="indicator--" + stable_guid(value), ObservableKey=key, ObservableValue=value,
        Pattern=f"[{key} = '{value}']", Confidence=confidence, IsActive=active,
        ValidFrom=datetime(2026, 10, 20), ValidUntil=until,
        SourceSystem="Cvicny TI feed", Tags=tags,
        Data={"type": "indicator", "name": name, "indicator_types": ["malicious-activity"]})


def noise_indicators():
    for i in range(6):
        indicator(at(2, f"00:0{i}"), "ipv4-addr:value", f"203.0.113.{200 + i}",
                  rng.choice([40, 55, 70]), True, "Adresa ze seznamu skenerů", "scanner",
                  datetime(2026, 12, 31))
    for i, host in enumerate(["vyhra-telefon", "balik-doplatek", "overeni-banky"]):
        indicator(at(2, f"00:1{i}"), "domain-name:value", host + ".example", 60, True,
                  "Podvodná doména", "phishing", datetime(2026, 12, 31))
    indicator(at(2, "00:20"), "ipv4-addr:value", "192.0.2.143", 30, False,
              "Starý záznam, adresa už patří jinému webu", "expired", datetime(2026, 10, 31))


def alert(when, title, category, severity, service, detection, techniques, evidence,
          attack=False):
    alert_id = "zk" + digest(title + str(when), 16)
    add("AlertInfo", attack, Timestamp=when, AlertId=alert_id, Title=title,
        Category=category, Severity=severity, ServiceSource=service,
        DetectionSource=detection, AttackTechniques=json.dumps(techniques))
    for item in evidence:
        add("AlertEvidence", attack, Timestamp=when, AlertId=alert_id, Title=title,
            Severity=severity, ServiceSource=service, **item)


def noise_alerts():
    alert(at(2, "10:12:00"), "Unwanted software was prevented", "Malware", "Informational",
          "Microsoft Defender for Endpoint", "Antivirus", [],
          [{"EntityType": "File", "EvidenceRole": "Impacted",
            "DeviceName": BY_LOGIN["filip.marek"].device, "FileName": "lista-prohlizece.exe"}])
    alert(at(4, "13:31:00"), "Email reported by user as not junk", "InitialAccess", "Low",
          "Microsoft Defender for Office 365", "Defender for Office 365", [],
          [{"EntityType": "User", "EvidenceRole": "Impacted",
            "AccountUpn": BY_LOGIN["eva.novotna"].upn}])
    alert(at(5, "11:05:00"), "Unfamiliar sign-in properties", "InitialAccess", "Low",
          "Microsoft Entra ID Protection", "Microsoft Entra ID Protection", [],
          [{"EntityType": "User", "EvidenceRole": "Impacted",
            "AccountUpn": BY_LOGIN["michal.urban"].upn},
           {"EntityType": "Ip", "EvidenceRole": "Related", "RemoteIP": "192.0.2.88"}])


# --------------------------------------------------------------------------
# Příběh útoku (pohled obránce)
# --------------------------------------------------------------------------
SPRAY_FAKE = ["info", "admin", "sklad", "fakturace", "recepce", "test"]


def attack_scan_and_spray():
    start = at(2, "01:55")
    for i, port in enumerate([21, 22, 80, 443, 445, 3389, 8080, 8443]):
        firewall(plus(start, i * 7), "deny" if port not in (22, 443) else "allow", SPRAY_IP,
                 LINUX_PUBLIC_IP, port, "unknown", 60, 0,
                 "Traffic denied" if port not in (22, 443) else "Traffic allowed", "3",
                 attack=True)
    story(start, f"Adresa {SPRAY_IP} zkouší 8 portů na veřejné adrese firmy.", "CommonSecurityLog")

    names = {u.login: u.name for u in USERS}
    for wave, clock in enumerate(("02:10", "02:34")):
        logins = [u.login for u in USERS] + SPRAY_FAKE
        rng.shuffle(logins)
        for i, login in enumerate(logins):
            when = plus(at(2, clock), i * 55 + rng.randrange(0, 20))
            hit = wave == 1 and login == VICTIM_MAIL.login
            result, text = "50126", BAD_PASSWORD
            if login in SPRAY_FAKE:
                result, text = "50034", "The user account does not exist in the directory."
            if hit:
                result, text = "0", ""
                story(when, f"Uhodnuté heslo: účet {VICTIM_MAIL.upn} se přihlásil z {SPRAY_IP} bez MFA.",
                      "SigninLogs")
            signin(when, f"{login}@{DOMAIN}", names.get(login, login), SPRAY_IP, "NL",
                   "Amsterdam", "Office 365 Exchange Online", "Other clients", result, text,
                   risk="medium", system="", browser="", attack=True)
    story(at(2, "02:10"), "Password spray: 22 účtů, u každého 2 pokusy ve dvou vlnách.", "SigninLogs")

    start = at(2, "03:05")
    for i in range(12):
        name = ["root", "admin", "oracle", "ubuntu"][i % 4]
        known = "" if name == "root" else "invalid user "
        syslog(plus(start, i * 31), "sshd", 4100 + i,
               f"Failed password for {known}{name} from {SPRAY_IP} port {40000 + i * 13} ssh2",
               "auth", "err", attack=True)
    story(start, f"12 neúspěšných pokusů o SSH na zk-lnx-web01 ze stejné adresy {SPRAY_IP}.", "Syslog")


def attack_mailbox():
    when = at(2, "19:32:18")
    signin(when, VICTIM_MAIL.upn, VICTIM_MAIL.name, FOREIGN_IP, "SG", "Singapore",
           "Office 365 Exchange Online", "Browser", "0", risk="high", system="Linux",
           browser="Firefox 128.0", attack=True)
    story(when, f"Přihlášení {VICTIM_MAIL.upn} ze Singapuru ({FOREIGN_IP}), uživatel jinak pracuje z Prahy.",
          "SigninLogs")
    when = at(2, "19:41:05")
    parameters = [{"Name": "Name", "Value": "."},
                  {"Name": "SubjectOrBodyContainsWords", "Value": "faktura;heslo;IT podpora"},
                  {"Name": "MoveToFolder", "Value": "RSS Feeds"},
                  {"Name": "MarkAsRead", "Value": "True"}]
    add("OfficeActivity", True, TimeGenerated=when, RecordType="ExchangeAdmin",
        Operation="New-InboxRule", OfficeWorkload="Exchange", UserId=VICTIM_MAIL.upn,
        ClientIP=FOREIGN_IP, ResultStatus="True", OfficeObjectId=".",
        Parameters=json.dumps(parameters, ensure_ascii=False), UserAgent="Firefox 128.0")
    cloud_app(plus(when, 2), VICTIM_MAIL, "New-InboxRule", "Microsoft Exchange Online",
              FOREIGN_IP, "SG", "Singapore", "Firefox 128.0", ".", "Create",
              {"Operation": "New-InboxRule", "UserId": VICTIM_MAIL.upn, "Parameters": parameters},
              attack=True)
    story(when, "Ve schránce vzniká pravidlo s názvem „.“, které schovává poštu do složky RSS Feeds.",
          "OfficeActivity, CloudAppEvents")


def attack_phishing():
    when = at(3, "08:14:20")
    message = guid()
    recipients = [("lucie.horakova", True), ("jana.mala", True), ("petr.svoboda", True),
                  ("alena.kucerova", True), ("filip.marek", False), ("hana.ruzickova", False)]
    for i, (login, delivered) in enumerate(recipients):
        add("EmailEvents", True, Timestamp=plus(when, i), NetworkMessageId=message,
            SenderFromAddress="fakturace@" + PHISH_DOMAIN, SenderFromDomain=PHISH_DOMAIN,
            SenderIPv4=PHISH_SENDER_IP, RecipientEmailAddress=BY_LOGIN[login].upn,
            Subject="Faktura 2026-1187 k úhradě", EmailDirection="Inbound",
            DeliveryAction="Delivered" if delivered else "Junked",
            DeliveryLocation="Inbox/folder" if delivered else "Junk folder",
            ThreatTypes="" if delivered else "Phish", UrlCount=1, AttachmentCount=0)
    story(when, f"Phishing z podobné domény {PHISH_DOMAIN} šesti lidem, čtyřem do doručené pošty.",
          "EmailEvents")
    when = at(3, "08:37:44")
    add("UrlClickEvents", True, Timestamp=when, Url=PHISH_URL, ActionType="ClickAllowed",
        AccountUpn=VICTIM_PC.upn, Workload="Email", NetworkMessageId=message,
        IPAddress=VICTIM_PC.office_ip, IsClickedThrough=True, ThreatTypes="")
    story(when, f"Na odkaz klikla jediná osoba: {VICTIM_PC.upn}.", "UrlClickEvents")
    return message


def attack_workstation():
    user, device = VICTIM_PC, VICTIM_PC.device
    system = "C:\\Windows\\System32"
    shell = system + "\\WindowsPowerShell\\v1.0"
    office = "C:\\Program Files\\Microsoft Office\\root\\Office16"
    document = "faktura-2026-1187.docm"
    word_command = f'"WINWORD.EXE" /n "C:\\Users\\{user.login}\\Downloads\\{document}"'
    shell_command = "powershell.exe -NoProfile -EncodedCommand " + FAKE_ENCODED

    file_event(at(3, "08:39:02"), device, user.login, "FileCreated", document,
               f"C:\\Users\\{user.login}\\Downloads", 48_213, "msedge.exe", PHISH_URL, attack=True)
    story(at(3, "08:39:02"), f"Na zk-nb-07 se stáhl dokument {document}.", "DeviceFileEvents")
    process(at(3, "08:40:51"), device, user.login, user.upn, "winword.exe", office,
            word_command, "explorer.exe", "explorer.exe", "userinit.exe", attack=True)
    process(at(3, "08:41:07"), device, user.login, user.upn, "powershell.exe", shell,
            shell_command, "winword.exe", word_command, "explorer.exe", attack=True)
    story(at(3, "08:41:07"), "winword.exe spouští powershell.exe s kódovaným příkazem.",
          "DeviceProcessEvents")

    first = at(3, "08:42:00")
    for i in range(10):
        when = plus(first, i * 1800 + rng.randrange(0, 25))
        network(when, device, user.ip, user.login, C2_IP, 443, "", "powershell.exe",
                shell_command, attack=True)
        if i < 6:
            firewall(plus(when, 1), "allow", user.ip, C2_IP, 443, "ssl",
                     rng.randrange(900, 1400), rng.randrange(300, 700), "Traffic allowed",
                     attack=True)
    story(first, f"Pravidelná spojení po 30 minutách na {C2_IP}; adresa je v ThreatIntelIndicators.",
          "DeviceNetworkEvents, CommonSecurityLog")

    for clock, name, command in (("09:05:10", "whoami.exe", "whoami /groups"),
                                 ("09:05:42", "net.exe", 'net group "Domain Admins" /domain'),
                                 ("09:06:30", "nltest.exe", "nltest /dclist:zelenakancelar")):
        process(at(3, clock), device, user.login, user.upn, name, system, command,
                "powershell.exe", shell_command, "winword.exe", attack=True)
    story(at(3, "09:05:10"), "Průzkum prostředí: whoami, net group, nltest.", "DeviceProcessEvents")


def attack_lateral_movement():
    user, account = VICTIM_PC, "svc-zaloha"
    station = "ZK-NB-07"
    start = at(4, "09:48")
    for i in range(16):
        when = plus(start, i * 38)
        security_event(when, "ZK-SRV-FILE01", 4625, account, user.ip, station, 3, attack=True)
        if i % 4 == 0:
            logon(when, FILE_SERVER, account, "Network", False, user.ip, "zk-nb-07", attack=True)
    story(start, f"16 neúspěšných přihlášení (4625) účtu {account} na ZK-SRV-FILE01 z {user.ip}.",
          "SecurityEvent, DeviceLogonEvents")

    when = at(4, "10:12:09")
    process(plus(when, -20), user.device, user.login, user.upn, "mstsc.exe",
            "C:\\Windows\\System32", "mstsc.exe /v:zk-srv-file01", "powershell.exe",
            "powershell.exe -NoProfile -EncodedCommand " + FAKE_ENCODED, "winword.exe", attack=True)
    network(plus(when, -15), user.device, user.ip, user.login, FILE_SERVER_IP, 3389, "",
            "mstsc.exe", "mstsc.exe /v:zk-srv-file01", attack=True)
    security_event(when, "ZK-SRV-FILE01", 4624, account, user.ip, station, 10, attack=True)
    security_event(plus(when, 1), "ZK-SRV-FILE01", 4672, account, attack=True)
    logon(when, FILE_SERVER, account, "RemoteInteractive", True, user.ip, "zk-nb-07",
          local_admin=True, attack=True)
    story(when, f"Úspěšné RDP (4624, typ 10) ze zk-nb-07 na souborový server pod účtem {account}.",
          "SecurityEvent, DeviceLogonEvents, DeviceNetworkEvents")

    folder = "C:\\ProgramData\\zal"
    for i, name in enumerate(["mzdy-2026.xlsx", "smlouvy-dodavatele.docx", "zakaznici.csv",
                              "rozpocet-2027.xlsx", "personalni-prehled.xlsx", "ceny-nakup.xlsx"]):
        file_event(at(4, f"10:2{i}:15"), FILE_SERVER, account, "FileCreated", name, folder,
                   rng.randrange(90_000, 4_000_000), "explorer.exe", attack=True)
    process(at(4, "10:31:40"), FILE_SERVER, account, "", "7z.exe", "C:\\Program Files\\7-Zip",
            "7z.exe a zal.7z", "cmd.exe", "cmd.exe", "explorer.exe", attack=True)
    file_event(at(4, "10:32:05"), FILE_SERVER, account, "FileCreated", "zal.7z", folder,
               46_120_500, "7z.exe", attack=True)
    story(at(4, "10:20:15"), "Na serveru se kopírují firemní soubory a balí do archivu zal.7z.",
          "DeviceFileEvents, DeviceProcessEvents")

    when = at(4, "10:40:30")
    network(when, FILE_SERVER, FILE_SERVER_IP, account, C2_IP, 443, "", "curl.exe",
            "curl.exe ZASTUPNY-TEXT", attack=True)
    firewall(plus(when, 1), "allow", FILE_SERVER_IP, C2_IP, 443, "ssl", 46_310_244, 5_120,
             "Traffic allowed", attack=True)
    story(when, f"Ze serveru odchází asi 46 MB na {C2_IP}.", "CommonSecurityLog, DeviceNetworkEvents")


def attack_cloud():
    user = VICTIM_PC
    when = at(4, "11:02:33")
    signin(when, user.upn, user.name, FOREIGN_IP, "SG", "Singapore", "SharePoint Online",
           "Browser", "0", risk="high", system="Linux", browser="Firefox 128.0", attack=True)
    story(when, f"Přihlášení {user.upn} ze stejné singapurské adresy {FOREIGN_IP}.", "SigninLogs")

    start = at(4, "11:20")
    for i in range(24):
        name = f"zakazka-{2026100 + i}.docx"
        moment = plus(start, i * 33)
        add("OfficeActivity", True, TimeGenerated=moment, RecordType="SharePointFileOperation",
            Operation="FileDownloaded", OfficeWorkload="SharePoint", UserId=user.upn,
            ClientIP=FOREIGN_IP, OfficeObjectId=sharepoint_url("zakazky", name),
            SourceFileName=name, UserAgent=UA_SCRIPT)
        if i % 4 == 0:
            cloud_app(plus(moment, 1), user, "FileDownloaded", "Microsoft SharePoint Online",
                      FOREIGN_IP, "SG", "Singapore", UA_SCRIPT, name, "Download",
                      {"Operation": "FileDownloaded", "UserId": user.upn}, attack=True)
    story(start, "Hromadné stažení 24 souborů ze SharePointu za necelých 13 minut.",
          "OfficeActivity, CloudAppEvents")

    start = at(4, "12:05")
    uris = ["users?$top=999", "users?$top=999&$skiptoken=strana2", "groups?$top=999",
            "directoryRoles", "users?$select=displayName,mail,jobTitle"]
    for i in range(10):
        graph_call(plus(start, i * 12), uris[i % 5], user, "neznama-aplikace", FOREIGN_IP,
                   UA_SCRIPT, rng.randrange(60_000, 400_000),
                   "User.Read.All Directory.Read.All", attack=True)
    story(start, "Skript přes Graph API vypisuje uživatele, skupiny a role (10 volání).",
          "MicrosoftGraphActivityLogs")

    for clock in ("07:50:12", "07:51:40"):
        signin(at(5, clock), user.upn, user.name, FOREIGN_IP, "SG", "Singapore",
               "SharePoint Online", "Browser", "50126", BAD_PASSWORD, risk="high",
               system="Linux", browser="Firefox 128.0", attack=True)
    story(at(5, "07:50:12"), "Po resetu hesla se útočník zkouší přihlásit znovu, neúspěšně.",
          "SigninLogs")


def attack_indicators():
    indicator(at(2, "00:30"), "ipv4-addr:value", C2_IP, 90, True,
              "Řídicí server z cvičné kampaně", "c2", datetime(2026, 12, 31), attack=True)
    indicator(at(4, "14:00"), "domain-name:value", PHISH_DOMAIN, 85, True,
              "Napodobenina firemní domény", "phishing", datetime(2026, 12, 31), attack=True)


def attack_alerts(message):
    endpoint, edr = "Microsoft Defender for Endpoint", "EDR"
    alert(at(2, "02:58:00"), "Password Spray", "CredentialAccess", "High",
          "Microsoft Entra ID Protection", "Microsoft Entra ID Protection",
          ["Password Spraying (T1110.003)"],
          [{"EntityType": "Ip", "EvidenceRole": "Related", "RemoteIP": SPRAY_IP},
           {"EntityType": "User", "EvidenceRole": "Impacted", "AccountUpn": VICTIM_MAIL.upn}],
          attack=True)
    alert(at(2, "19:45:00"), "Suspicious inbox manipulation rule", "DefenseEvasion", "Medium",
          "Microsoft Defender for Cloud Apps", "Microsoft Defender for Cloud Apps",
          ["Email Hiding Rules (T1564.008)"],
          [{"EntityType": "User", "EvidenceRole": "Impacted", "AccountUpn": VICTIM_MAIL.upn},
           {"EntityType": "Ip", "EvidenceRole": "Related", "RemoteIP": FOREIGN_IP}], attack=True)
    alert(at(3, "08:52:00"), "Suspicious PowerShell command line", "Execution", "High",
          endpoint, edr, ["PowerShell (T1059.001)"],
          [{"EntityType": "Process", "EvidenceRole": "Related", "DeviceName": VICTIM_PC.device,
            "AccountUpn": VICTIM_PC.upn, "FileName": "powershell.exe",
            "ProcessCommandLine": "powershell.exe -NoProfile -EncodedCommand " + FAKE_ENCODED},
           {"EntityType": "File", "EvidenceRole": "Related", "DeviceName": VICTIM_PC.device,
            "FileName": "faktura-2026-1187.docm"},
           {"EntityType": "MailMessage", "EvidenceRole": "Related", "AccountUpn": VICTIM_PC.upn,
            "NetworkMessageId": message}], attack=True)
    alert(at(3, "09:10:00"), "Connection to a custom network indicator", "CommandAndControl",
          "High", endpoint, "Custom TI", ["Web Protocols (T1071.001)"],
          [{"EntityType": "Ip", "EvidenceRole": "Related", "DeviceName": VICTIM_PC.device,
            "RemoteIP": C2_IP},
           {"EntityType": "Machine", "EvidenceRole": "Impacted", "DeviceName": VICTIM_PC.device}],
          attack=True)
    alert(at(4, "11:40:00"), "Mass download by a single user", "Collection", "Medium",
          "Microsoft Defender for Cloud Apps", "Microsoft Defender for Cloud Apps",
          ["Sharepoint (T1213.002)"],
          [{"EntityType": "User", "EvidenceRole": "Impacted", "AccountUpn": VICTIM_PC.upn},
           {"EntityType": "Ip", "EvidenceRole": "Related", "RemoteIP": FOREIGN_IP},
           {"EntityType": "Url", "EvidenceRole": "Related",
            "RemoteUrl": "https://zelenakancelar.sharepoint.example/sites/zakazky"}], attack=True)


# --------------------------------------------------------------------------
# Kontroly a zápis
# --------------------------------------------------------------------------
def verify_schema():
    if not SCHEMA.exists():
        print("Pozor: research/schema.json chybí, názvy sloupců neověřuji.")
        return
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    problems = []
    for table, columns in TABLES.items():
        known = schema.get(table, {}).get("cols", {})
        for name, kind in columns:
            if known.get(name) != kind:
                problems.append(f"{table}.{name}: čekám {kind}, ve schématu je {known.get(name)}")
    if problems:
        raise SystemExit("Nesouhlasí schéma:\n" + "\n".join(problems))


def iso(value):
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def json_value(value):
    return iso(value) if isinstance(value, datetime) else value


def csv_value(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return json_value(value)


def kql_value(value, kind):
    if value is None:
        return f"{kind}(null)"
    if kind == "string":
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if kind == "datetime":
        return f"datetime({iso(value)})"
    if kind == "dynamic":
        return "dynamic(" + json.dumps(value, ensure_ascii=False) + ")"
    if kind == "bool":
        return "true" if value else "false"
    return str(value)


def build_json():
    blocks = []
    for table, columns in TABLES.items():
        rows = ",\n".join(
            json.dumps([json_value(v) for v in row], ensure_ascii=False, separators=(",", ":"))
            for row in ROWS[table])
        header = json.dumps([list(c) for c in columns], separators=(",", ":"))
        blocks.append(f'"{table}":{{"columns":{header},"rows":[\n{rows}\n]}}')
    return "{\n" + ",\n".join(blocks) + "\n}\n"


def build_kql():
    # Bez prázdných řádků: editor by jinak skript rozdělil na více dotazů.
    lines = ["// Cvičná data Zelená kancelář s.r.o. Vygenerováno skriptem generate.py.",
             "// Vlož potřebné příkazy let před svůj dotaz."]
    for table, columns in TABLES.items():
        lines.append(f"let {table} = datatable({', '.join(f'{n}:{k}' for n, k in columns)})[")
        body = [", ".join(kql_value(v, kind) for v, (_, kind) in zip(row, columns))
                for row in ROWS[table]]
        lines.append(",\n".join(body))
        lines.append("];")
    return "\n".join(lines) + "\n"


def build_readme(total):
    lines = ["# Cvičná data: Zelená kancelář s.r.o.", "",
             "Smyšlené logy z 2. až 5. listopadu 2026 (UTC). Firma, lidé, domény i adresy jsou",
             "vymyšlené. Většina řádků je běžný provoz, mezi nimi je jeden souvislý příběh,",
             "který máš najít. Řešení je v souboru `SOLUTION-pribeh.md`, otevři ho až nakonec.", "",
             "Soubory vytvoří `python3 labs/data/generate.py`. Pevný seed zaručuje stejná data.", "",
             "- `<Tabulka>.csv`: jedna tabulka na soubor",
             "- `data.json`: všechny tabulky pro offline pískoviště",
             "- `data.kql`: příkazy `let` s `datatable`, které vložíš před dotaz", "",
             "Tabulky mají jen část skutečných sloupců. Názvy a typy odpovídají dokumentaci.",
             "Data jsou z listopadu 2026. V ostrém portálu proto místo `ago()` piš pevná data;",
             "offline pískoviště má čas zastavený na 2026-11-06 00:00 UTC.", "",
             "| Tabulka | Řádků | Sloupců | Čas | Co obsahuje |",
             "| --- | ---: | ---: | --- | --- |"]
    for table, columns in TABLES.items():
        lines.append(f"| {table} | {len(ROWS[table])} | {len(columns)} | {columns[0][0]} | {DESCRIPTIONS[table]} |")
    lines += [f"| **Celkem** | **{total}** | | | |", ""]
    return "\n".join(lines)


def build_solution(total):
    attack = sum(ATTACK.values())
    lines = ["# Řešení: časová osa útoku", "", "Pozor, tady je celé řešení. Časy jsou v UTC.", "",
             "| Čas | Co se stalo | Kde to najdeš |", "| --- | --- | --- |"]
    for when, text, table in sorted(TIMELINE, key=lambda item: item[0]):
        lines.append(f"| {when:%Y-%m-%d %H:%M:%S} | {text} | {table} |")
    lines += ["", "## Klíčové stopy", "",
              f"- Password spray, sken portů a SSH: `{SPRAY_IP}`",
              f"- Přihlášení ze Singapuru, stahování a Graph API: `{FOREIGN_IP}`",
              f"- Odesílatel phishingu: `{PHISH_SENDER_IP}`, doména `{PHISH_DOMAIN}`",
              f"- Řídicí server z indikátorů: `{C2_IP}`",
              f"- Zneužité účty: `{VICTIM_MAIL.upn}`, `{VICTIM_PC.upn}`, `svc-zaloha`",
              "- Zasažená zařízení: `zk-nb-07`, `zk-srv-file01`", "",
              "## Falešné stopy", "",
              "- michal.urban v Berlíně: služební cesta, přihlášení s MFA.",
              "- hana.ruzickova a New-InboxRule: běžné pravidlo na newslettery z firemní adresy.",
              "- Kódovaný PowerShell pod zk-sprava.exe: nástroj správy zařízení.",
              "- ondrej.benes a RDP na souborový server: správce serveru.",
              "- 192.0.2.143 v indikátorech: neaktivní, prošlý záznam.", "",
              f"K útoku patří {attack} z {total} řádků ({attack * 100 // total} %).", "",
              "| Tabulka | Řádků útoku |", "| --- | ---: |"]
    lines += [f"| {table} | {ATTACK[table]} |" for table in TABLES]
    return "\n".join(lines) + "\n"


def main():
    verify_schema()
    for step in (noise_signins, noise_emails, noise_clicks, noise_processes, noise_network,
                 noise_logons, noise_files, noise_office, noise_cloud_apps,
                 noise_security_events, noise_syslog, noise_firewall, noise_graph,
                 noise_indicators, noise_alerts):
        step()
    attack_scan_and_spray()
    attack_mailbox()
    message = attack_phishing()
    attack_workstation()
    attack_lateral_movement()
    attack_cloud()
    attack_indicators()
    attack_alerts(message)

    for rows in ROWS.values():
        rows.sort(key=lambda row: row[0])
    total = sum(len(rows) for rows in ROWS.values())
    if total > MAX_ROWS:
        raise SystemExit(f"Příliš mnoho řádků: {total} (limit {MAX_ROWS}).")
    data_json = build_json()
    size = len(data_json.encode("utf-8"))
    if size > MAX_JSON_BYTES:
        raise SystemExit(f"data.json je příliš velký: {size} B (limit {MAX_JSON_BYTES}).")

    for table, columns in TABLES.items():
        with open(HERE / f"{table}.csv", "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow([name for name, _ in columns])
            writer.writerows([csv_value(v) for v in row] for row in ROWS[table])
    outputs = {"data.json": data_json, "data.kql": build_kql(),
               "README.md": build_readme(total), "SOLUTION-pribeh.md": build_solution(total)}
    for name, text in outputs.items():
        with open(HERE / name, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    print(f"Hotovo: {total} řádků, z toho {sum(ATTACK.values())} k příběhu, data.json {size} B.")


if __name__ == "__main__":
    main()
