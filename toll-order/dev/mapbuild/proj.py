import math
YMAX = 1230
def bng(lon, lat):
    a, b, F0 = 6377563.396, 6356256.909, 0.9996012717
    lat0, lon0, N0, E0 = math.radians(49), math.radians(-2), -100000, 400000
    e2 = 1 - (b*b)/(a*a); n = (a-b)/(a+b)
    phi, lam = math.radians(lat), math.radians(lon)
    s, c, t = math.sin(phi), math.cos(phi), math.tan(phi)
    nu = a*F0/math.sqrt(1-e2*s*s); rho = a*F0*(1-e2)/(1-e2*s*s)**1.5; eta2 = nu/rho-1
    n2, n3 = n*n, n*n*n; dp, sp = phi-lat0, phi+lat0
    M = b*F0*((1+n+5/4*n2+5/4*n3)*dp-(3*n+3*n2+21/8*n3)*math.sin(dp)*math.cos(sp)
        +(15/8*n2+15/8*n3)*math.sin(2*dp)*math.cos(2*sp)-(35/24*n3)*math.sin(3*dp)*math.cos(3*sp))
    I = M+N0; II = nu/2*s*c; III = nu/24*s*c**3*(5-t*t+9*eta2); IIIA = nu/720*s*c**5*(61-58*t*t+t**4)
    IV = nu*c; V = nu/6*c**3*(nu/rho-t*t); VI = nu/120*c**5*(5-18*t*t+t**4+14*eta2-58*t*t*eta2)
    dl = lam-lon0
    N = I+II*dl**2+III*dl**4+IIIA*dl**6; E = E0+IV*dl+V*dl**3+VI*dl**5
    return (E/1000, YMAX-N/1000)
