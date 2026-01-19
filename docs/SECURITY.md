# Security Best Practices

## Authentication & Authorization

### Password Security
- **Bcrypt hashing** with cost factor 12
- **Minimum 12 characters** with complexity requirements
- **No password reuse** (implement history check in production)
- **Account lockout** after 5 failed attempts (implement in production)

### Token Management
- **Short-lived tokens** (15 minutes for access, 7 days for refresh)
- **Secure storage** (httpOnly cookies in production)
- **Token rotation** on refresh
- **Immediate invalidation** on logout

## Input Validation

### Always Validate
1. **Email format** - regex validation
2. **Payload length** - max 10,000 characters
3. **Special characters** - limit to prevent attacks
4. **IP addresses** - validate format and range
5. **File uploads** - type, size, content validation

### Sanitization
- Remove null bytes (`\x00`)
- Escape HTML entities
- Strip dangerous SQL characters
- Validate JSON structure

## API Security

### Rate Limiting
- **Authenticated users**: 100 req/min, 10,000 req/hour
- **Anonymous users**: 10 req/min, 100 req/hour
- **IP-based tracking** with Redis (production)
- **Exponential backoff** on repeated violations

### CORS Configuration
```python
# Production CORS settings
allow_origins=["https://yourdomain.com"]
allow_credentials=True
allow_methods=["GET", "POST"]
allow_headers=["Content-Type", "Authorization"]
```

### Security Headers
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
Strict-Transport-Security: max-age=31536000
```

## Database Security

### SQL Injection Prevention
1. **Always use parameterized queries**
2. **Never concatenate user input**
3. **Validate all inputs** before database operations
4. **Use ORM** (SQLAlchemy) for type safety

### Example (Secure):
```python
# Good
user = db.query(User).filter(User.email == email).first()

# Bad
user = db.execute(f"SELECT * FROM users WHERE email='{email}'")
```

## Secrets Management

### Environment Variables
- **Never commit** `.env` to git
- **Use strong secrets** (32+ characters, random)
- **Rotate regularly** (every 90 days)
- **Different secrets** for dev/staging/prod

### Generate Secure Keys
```bash
# SECRET_KEY
python3 -c "import secrets; print(secrets.token_hex(32))"

# API Keys
python3 -c "import secrets; print('sk_live_' + secrets.token_urlsafe(32))"
```

## Deployment Security

### HTTPS Only
- **Force HTTPS** in production
- **HSTS header** with long max-age
- **Valid SSL certificate** (Let's Encrypt)
- **Redirect HTTP to HTTPS**

### Firewall Rules
```bash
# Allow only necessary ports
ufw allow 22/tcp   # SSH
ufw allow 80/tcp   # HTTP (redirect)
ufw allow 443/tcp  # HTTPS
ufw enable
```

### Monitoring
- **Log all authentication attempts**
- **Alert on suspicious activity**
- **Monitor rate limit violations**
- **Track failed login attempts**

## Code Security

### Avoid Common Pitfalls
1. **No hardcoded secrets**
2. **No debug mode in production**
3. **No verbose error messages** to users
4. **No directory listing**
5. **No unnecessary dependencies**

### Dependency Security
```bash
# Check for vulnerabilities
pip install safety
safety check

# Update dependencies
pip list --outdated
pip install --upgrade <package>
```

## Incident Response

### If Compromised
1. **Immediately rotate** all secrets
2. **Invalidate** all active sessions
3. **Review** access logs
4. **Patch** vulnerability
5. **Notify** affected users
6. **Document** incident

### Regular Audits
- **Weekly**: Review access logs
- **Monthly**: Update dependencies
- **Quarterly**: Penetration testing
- **Yearly**: Full security audit

## Compliance

### Data Protection
- **Encrypt** sensitive data at rest
- **Use TLS** for data in transit
- **Minimize** data collection
- **Implement** data retention policies
- **Provide** data export/deletion

### Logging
- **Log security events** (auth, access, errors)
- **Redact PII** from logs
- **Secure log storage**
- **Regular log review**
- **Retain logs** per compliance requirements

## Security Checklist

- [ ] All secrets in environment variables
- [ ] HTTPS enabled with valid certificate
- [ ] Rate limiting configured
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention verified
- [ ] XSS protection enabled
- [ ] CSRF tokens implemented
- [ ] Security headers configured
- [ ] Error messages sanitized
- [ ] Logging with PII redaction
- [ ] Regular dependency updates
- [ ] Backup and recovery tested
- [ ] Incident response plan documented
- [ ] Security monitoring active

## Resources

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **CWE Top 25**: https://cwe.mitre.org/top25/
- **NIST Guidelines**: https://www.nist.gov/cybersecurity
- **Security Headers**: https://securityheaders.com/

---

**Remember**: Security is not a feature, it's a process. Continuously review and improve.
