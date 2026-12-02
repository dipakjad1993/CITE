"""SMTP delivery for CITE reports and OTP codes (stdlib only)."""
import datetime
import json
import os
import smtplib
from pathlib import Path
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

MAIL_CONFIG={}
try:
    _mail_cfg_path=Path(__file__).parent.parent.parent/'mail_config.json'
    if _mail_cfg_path.exists():
        MAIL_CONFIG.update(json.loads(_mail_cfg_path.read_text(encoding='utf-8')))
except Exception:
    pass

def _mail_setting(key,env,default=None):
    v=os.environ.get(env)
    if v: return v
    v=MAIL_CONFIG.get(key)
    return v if v is not None else default


def _send_email(to_addr,subject,html_body,attach_name=None,attach_bytes=None):
    host=_mail_setting('smtp_host','SMTP_HOST','')
    if not host:
        raise RuntimeError('SMTP is not configured. Fill mail_config.json (smtp_host/smtp_user/smtp_pass) or set SMTP_HOST/SMTP_USER/SMTP_PASS environment variables.')
    port=int(_mail_setting('smtp_port','SMTP_PORT','587'))
    user=_mail_setting('smtp_user','SMTP_USER','')
    pwd=_mail_setting('smtp_pass','SMTP_PASS','')
    frm=_mail_setting('smtp_from','SMTP_FROM',user or host)
    use_tls=str(_mail_setting('smtp_use_tls','SMTP_USE_TLS','true')).lower() in ('1','true','yes')
    msg=MIMEMultipart('alternative')
    msg['Subject']=subject
    msg['From']=frm
    msg['To']=to_addr
    msg.attach(MIMEText(html_body,'html','utf-8'))
    if attach_name and attach_bytes:
        part=MIMEApplication(attach_bytes,name=attach_name)
        part.add_header('Content-Disposition','attachment',filename=attach_name)
        msg.attach(part)
    server=smtplib.SMTP(host,int(port),timeout=30)
    server.ehlo()
    if use_tls:
        server.starttls()
        server.ehlo()
    if user:
        server.login(user,pwd)
    try:
        server.sendmail(frm,[to_addr],msg.as_string())
    finally:
        try: server.quit()
        except Exception: pass

