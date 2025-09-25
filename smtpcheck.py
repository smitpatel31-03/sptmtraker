import smtplib
import dns.resolver
import socket
import ssl

def connect_smtp(mx_host):
    ports = [25, 587, 465]  # 25=SMTP, 587=Submission, 465=SMTPS (SSL)
    for port in ports:
        try:
            print(f"Trying to connect to {mx_host}:{port} ...")
            if port == 465:  # SMTPS requires SSL
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(mx_host, port, timeout=10, context=context)
                server.ehlo()
            else:
                server = smtplib.SMTP(mx_host, port, timeout=10)
                server.ehlo()
                if port == 587:
                    server.starttls()
                    server.ehlo()
            print(f"✅ Connected to {mx_host}:{port}")
            return server
        except (socket.timeout, TimeoutError):
            print(f"⏳ Timeout on port {port}")
        except Exception as e:
            print(f"❌ Could not connect on port {port}: {e}")
    return None

def smtp_tickle(email):
    domain = email.split("@")[1]
    try:
        mx_records = dns.resolver.resolve(domain, 'MX')
        mx_hosts = sorted([(r.preference, str(r.exchange)) for r in mx_records])
        mx_host = mx_hosts[0][1]
        print(f"Found MX host: {mx_host}")
    except Exception as e:
        return f"❌ Could not resolve MX records for {domain}: {e}"

    server = connect_smtp(mx_host)
    if not server:
        return "❌ Could not connect to mail server on any port."

    try:
        server.mail("test@example.com")
        code, message = server.rcpt(email)
        if code == 250:
            result = f"✅ Mailbox {email} seems to exist."
        elif code == 550:
            result = f"❌ Mailbox {email} does not exist."
        else:
            result = f"⚠️ Unexpected response {code}: {message.decode()}"
        server.quit()
        return result
    except Exception as e:
        return f"❌ Error during SMTP conversation: {e}"

# Example usage
if __name__ == "__main__":
    email_to_check = "info@shriiitrackingsolution.in"
    print(smtp_tickle(email_to_check))
