import os, random, csv
from io import StringIO
from datetime import datetime, timedelta
from collections import defaultdict
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import StreamingResponse
from sqlalchemy import create_engine, String, Integer, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()
URL=os.getenv("DATABASE_URL","sqlite:///./transport.db")
engine=create_engine(URL,connect_args={"check_same_thread":False} if URL.startswith("sqlite") else {},pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,autoflush=False)
SECRET=os.getenv("SECRET_KEY","dev-secret-change-before-deploy")
pwd=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth=OAuth2PasswordBearer(tokenUrl="/api/auth/login")

class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    email:Mapped[str]=mapped_column(String(160),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    role:Mapped[str]=mapped_column(String(30),default="VIEWER")
class Depot(Base):
    __tablename__="depots"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    location:Mapped[str]=mapped_column(String(160))
class Bus(Base):
    __tablename__="buses"
    id:Mapped[int]=mapped_column(primary_key=True)
    registration:Mapped[str]=mapped_column(String(30),unique=True)
    depot_id:Mapped[int|None]=mapped_column(ForeignKey("depots.id"))
    capacity:Mapped[int]=mapped_column(Integer)
    bus_type:Mapped[str]=mapped_column(String(40),default="ORDINARY")
    status:Mapped[str]=mapped_column(String(20),default="ACTIVE")
class Route(Base):
    __tablename__="routes"
    id:Mapped[int]=mapped_column(primary_key=True)
    number:Mapped[str]=mapped_column(String(20),unique=True)
    name:Mapped[str]=mapped_column(String(150))
    origin:Mapped[str]=mapped_column(String(120))
    destination:Mapped[str]=mapped_column(String(120))
    distance_km:Mapped[float]=mapped_column(Float)
    duration_min:Mapped[int]=mapped_column(Integer)
    status:Mapped[str]=mapped_column(String(20),default="ACTIVE")
class Stop(Base):
    __tablename__="stops"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    latitude:Mapped[float]=mapped_column(Float)
    longitude:Mapped[float]=mapped_column(Float)
    location:Mapped[str]=mapped_column(String(160))
class RouteStop(Base):
    __tablename__="route_stops"
    id:Mapped[int]=mapped_column(primary_key=True)
    route_id:Mapped[int]=mapped_column(ForeignKey("routes.id"),index=True)
    stop_id:Mapped[int]=mapped_column(ForeignKey("stops.id"))
    sequence:Mapped[int]=mapped_column(Integer)
class Driver(Base):
    __tablename__="drivers"
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(120))
    license_number:Mapped[str]=mapped_column(String(50),unique=True)
    status:Mapped[str]=mapped_column(String(20),default="ACTIVE")
class Trip(Base):
    __tablename__="trips"
    id:Mapped[int]=mapped_column(primary_key=True)
    bus_id:Mapped[int]=mapped_column(ForeignKey("buses.id"),index=True)
    route_id:Mapped[int]=mapped_column(ForeignKey("routes.id"),index=True)
    driver_id:Mapped[int|None]=mapped_column(ForeignKey("drivers.id"))
    departure:Mapped[datetime]=mapped_column(DateTime,index=True)
    arrival:Mapped[datetime]=mapped_column(DateTime)
    status:Mapped[str]=mapped_column(String(20),default="COMPLETED")
class PassengerCount(Base):
    __tablename__="passenger_counts"
    id:Mapped[int]=mapped_column(primary_key=True)
    trip_id:Mapped[int]=mapped_column(ForeignKey("trips.id"),index=True)
    stop_id:Mapped[int]=mapped_column(ForeignKey("stops.id"))
    boarding:Mapped[int]=mapped_column(Integer)
    alighting:Mapped[int]=mapped_column(Integer)
    load:Mapped[int]=mapped_column(Integer)
    recorded_at:Mapped[datetime]=mapped_column(DateTime,index=True)
class Traffic(Base):
    __tablename__="traffic_data"
    id:Mapped[int]=mapped_column(primary_key=True)
    route_id:Mapped[int]=mapped_column(ForeignKey("routes.id"),index=True)
    stop_id:Mapped[int|None]=mapped_column(ForeignKey("stops.id"))
    level:Mapped[str]=mapped_column(String(20))
    speed_kmh:Mapped[float]=mapped_column(Float)
    recorded_at:Mapped[datetime]=mapped_column(DateTime)
class Prediction(Base):
    __tablename__="demand_predictions"
    id:Mapped[int]=mapped_column(primary_key=True)
    route_id:Mapped[int]=mapped_column(ForeignKey("routes.id"))
    forecast_date:Mapped[str]=mapped_column(String(20))
    forecast_hour:Mapped[int]=mapped_column(Integer)
    passengers:Mapped[float]=mapped_column(Float)
    model_version:Mapped[str]=mapped_column(String(60))
class OptimizedSchedule(Base):
    __tablename__="optimized_schedules"
    id:Mapped[int]=mapped_column(primary_key=True)
    route_id:Mapped[int]=mapped_column(ForeignKey("routes.id"))
    departure:Mapped[datetime]=mapped_column(DateTime)
    interval_min:Mapped[int]=mapped_column(Integer)
    expected_load:Mapped[int]=mapped_column(Integer)
    method:Mapped[str]=mapped_column(String(80))

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

def seed(db):
    if db.query(Route).count(): return
    random.seed(42)
    depot=Depot(name="Central Demo Depot",location="Synthetic sample city")
    db.add(depot); db.flush()
    names=[("R01","Central - North","Central","North"),("R02","Central - South","Central","South"),
    ("R03","Central - East","Central","East"),("R04","Central - West","Central","West"),
    ("R05","Market - University","Market","University"),("R06","Railway - Airport","Railway","Airport"),
    ("R07","Central - Industrial","Central","Industrial"),("R08","Lake - Hospital","Lake","Hospital"),
    ("R09","University - IT Park","University","IT Park"),("R10","South - Market","South","Market"),
    ("R11","North - Railway","North","Railway"),("R12","West - Hospital","West","Hospital"),
    ("R13","Airport - Market","Airport","Market"),("R14","IT Park - Central","IT Park","Central"),
    ("R15","Industrial - University","Industrial","University")]
    routes=[]
    for i,(n,name,o,d) in enumerate(names):
        x=Route(number=n,name=name,origin=o,destination=d,distance_km=8+i, duration_min=30+i*2)
        db.add(x); routes.append(x)
    db.flush()
    buses=[Bus(registration=f"TN-DEMO-{i:03}",depot_id=depot.id,capacity=random.choice([40,45,50,55,60])) for i in range(1,31)]
    drivers=[Driver(name=f"Demo Driver {i}",license_number=f"DEMO-LIC-{i:03}") for i in range(1,26)]
    stops=[Stop(name=f"Sample Stop {i:02}",latitude=11.0168+random.uniform(-.06,.06),
        longitude=76.9558+random.uniform(-.06,.06),location="Synthetic sample geography") for i in range(1,61)]
    db.add_all(buses+drivers+stops); db.flush()
    for ri,r in enumerate(routes):
        for seq in range(4): db.add(RouteStop(route_id=r.id,stop_id=stops[(ri*4+seq)%60].id,sequence=seq+1))
    base=datetime(2026,1,1,5,30)
    for n in range(1000):
        r=routes[n%len(routes)]; b=buses[n%len(buses)]
        hour=random.choice([6,7,8,9,11,13,15,16,17,18,19,20])
        dep=base+timedelta(days=n%90,hours=hour-5,minutes=random.choice([0,15,30,45]))
        t=Trip(bus_id=b.id,route_id=r.id,driver_id=drivers[n%len(drivers)].id,departure=dep,
               arrival=dep+timedelta(minutes=r.duration_min))
        db.add(t); db.flush()
        load=0
        for j in range(4):
            board=random.randint(3,18)+(random.randint(4,12) if hour in (7,8,17,18) else 0)
            alight=random.randint(0,min(load,10))
            load=max(0,load+board-alight)
            db.add(PassengerCount(trip_id=t.id,stop_id=stops[(r.id*4+j)%60].id,
                boarding=board,alighting=alight,load=load,recorded_at=dep+timedelta(minutes=j*8)))
        speed=random.uniform(10,42)
        db.add(Traffic(route_id=r.id,stop_id=stops[(r.id*4)%60].id,
            level="HIGH" if speed<18 else "MODERATE" if speed<28 else "LOW",
            speed_kmh=round(speed,1),recorded_at=dep))
    db.add(User(name="System Administrator",email="admin@transport.local",
        password_hash=pwd.hash("Admin@123"),role="ADMIN"))
    db.commit()

app=FastAPI(title="Smart Public Transport Optimization API",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:5173").split(","),
    allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(engine)
    with SessionLocal() as db: seed(db)

def auth(token:str=Depends(oauth),db:Session=Depends(get_db)):
    try:
        payload=jwt.decode(token,SECRET,algorithms=["HS256"]); user=db.get(User,int(payload["sub"]))
    except (JWTError,KeyError,ValueError): user=None
    if not user: raise HTTPException(401,"Invalid or expired token")
    return user

def roles(*allowed):
    def check(user=Depends(auth)):
        if user.role not in allowed: raise HTTPException(403,"Insufficient permissions")
        return user
    return check

class Login(BaseModel):
    email:str
    password:str
class BusIn(BaseModel):
    registration:str
    capacity:int=Field(gt=0,le=200)
    bus_type:str="ORDINARY"
class RouteIn(BaseModel):
    number:str
    name:str
    origin:str
    destination:str
    distance_km:float=Field(gt=0)
    duration_min:int=Field(gt=0)

@app.get("/")
def root(): return {"service":"Transit Optimization API","status":"running","dataset":"synthetic demo"}
@app.get("/api/health")
def health(): return {"status":"ok"}

@app.post("/api/auth/login")
def login(data:Login,db:Session=Depends(get_db)):
    u=db.query(User).filter_by(email=data.email).first()
    if not u or not pwd.verify(data.password,u.password_hash): raise HTTPException(401,"Incorrect email or password")
    token=jwt.encode({"sub":str(u.id),"role":u.role},SECRET,algorithm="HS256")
    return {"access_token":token,"token_type":"bearer","user":{"name":u.name,"email":u.email,"role":u.role}}
@app.get("/api/auth/me")
def me(u=Depends(auth)): return {"name":u.name,"email":u.email,"role":u.role}

@app.get("/api/analytics/dashboard")
def dashboard(db:Session=Depends(get_db),u=Depends(auth)):
    return {"total_buses":db.query(Bus).filter_by(status="ACTIVE").count(),
    "total_routes":db.query(Route).filter_by(status="ACTIVE").count(),"total_trips":db.query(Trip).count(),
    "total_boardings":int(db.query(func.sum(PassengerCount.boarding)).scalar() or 0),
    "average_load":round(float(db.query(func.avg(PassengerCount.load)).scalar() or 0),1),
    "data_label":"Synthetic demonstration data"}
@app.get("/api/analytics/passenger-demand")
def demand(db:Session=Depends(get_db),u=Depends(auth)):
    rows=db.query(Route.id,Route.number,Route.name,func.sum(PassengerCount.boarding),func.avg(PassengerCount.load))\
      .join(Trip,Trip.route_id==Route.id).join(PassengerCount,PassengerCount.trip_id==Trip.id)\
      .group_by(Route.id,Route.number,Route.name).order_by(func.sum(PassengerCount.boarding).desc()).all()
    return [{"route_id":r[0],"route_number":r[1],"route_name":r[2],"passengers":int(r[3] or 0),"average_load":round(float(r[4] or 0),1)} for r in rows]
@app.get("/api/analytics/peak-hours")
def peak(db:Session=Depends(get_db),u=Depends(auth)):
    rows=db.query(PassengerCount.recorded_at,PassengerCount.boarding).all(); sums=defaultdict(int)
    for dt,n in rows: sums[dt.hour]+=n
    return [{"hour":f"{h:02}","passengers":v} for h,v in sorted(sums.items())]
@app.get("/api/analytics/overcrowding")
def crowd(db:Session=Depends(get_db),u=Depends(auth)):
    rows=db.query(PassengerCount,Trip,Bus,Route,Stop).join(Trip,PassengerCount.trip_id==Trip.id)\
      .join(Bus,Trip.bus_id==Bus.id).join(Route,Trip.route_id==Route.id).join(Stop,PassengerCount.stop_id==Stop.id)\
      .filter(PassengerCount.load>Bus.capacity).order_by(PassengerCount.recorded_at.desc()).limit(200).all()
    return [{"route":r.number,"bus":b.registration,"stop":s.name,"load":p.load,"capacity":b.capacity,
      "utilization":round(100*p.load/b.capacity,1),"recorded_at":p.recorded_at.isoformat()} for p,t,b,r,s in rows]
@app.get("/api/predictions")
def predictions(db:Session=Depends(get_db),u=Depends(auth)):
    rows=db.query(Trip,PassengerCount).join(PassengerCount,PassengerCount.trip_id==Trip.id).all()
    groups=defaultdict(list)
    for t,p in rows: groups[(t.route_id,t.departure.weekday(),t.departure.hour)].append(p.boarding)
    return [{"route_id":k[0],"day_of_week":k[1],"hour":k[2],"predicted_passengers":round(sum(v)/len(v),1),"model":"historical-average-baseline"} for k,v in groups.items()]
@app.post("/api/optimization/run/{route_id}")
def optimize(route_id:int,db:Session=Depends(get_db),u=Depends(roles("ADMIN","TRANSPORT_MANAGER","ANALYST"))):
    route=db.get(Route,route_id)
    if not route: raise HTTPException(404,"Route not found")
    rows=db.query(Trip,PassengerCount).join(PassengerCount,PassengerCount.trip_id==Trip.id).filter(Trip.route_id==route_id).all()
    vals=[p.boarding for t,p in rows if t.departure.hour in (7,8,17,18)]
    peak_demand=sum(vals)/len(vals) if vals else 0
    cap=float(db.query(func.avg(Bus.capacity)).filter(Bus.status=="ACTIVE").scalar() or 45)
    trips=max(1,min(12,int(peak_demand/(cap*.8)+.999)))
    interval=max(5,60//trips)
    return {"route_id":route_id,"route_number":route.number,"route_name":route.name,
      "estimated_peak_hourly_demand":round(peak_demand,1),"average_bus_capacity":round(cap,1),
      "recommended_trips_per_hour":trips,"recommended_interval_minutes":interval,
      "estimated_wait_minutes":round(interval/2,1),"method":"transparent frequency heuristic",
      "limitations":"Indicative recommendation only; driver duties, bus turnaround, depot allocation and a full fleet schedule are not solved."}

@app.get("/api/buses")
def buses(db:Session=Depends(get_db),u=Depends(auth)):
    return [{"id":b.id,"registration":b.registration,"capacity":b.capacity,"bus_type":b.bus_type,"status":b.status} for b in db.query(Bus).all()]
@app.post("/api/buses")
def add_bus(data:BusIn,db:Session=Depends(get_db),u=Depends(roles("ADMIN"))):
    b=Bus(**data.model_dump());db.add(b)
    try: db.commit();db.refresh(b)
    except Exception: db.rollback();raise HTTPException(409,"Could not create bus; registration may already exist")
    return {"id":b.id,"registration":b.registration}
@app.get("/api/routes")
def routes(db:Session=Depends(get_db),u=Depends(auth)):
    return [{"id":r.id,"number":r.number,"name":r.name,"origin":r.origin,"destination":r.destination,
      "distance_km":r.distance_km,"duration_min":r.duration_min} for r in db.query(Route).all()]
@app.post("/api/routes")
def add_route(data:RouteIn,db:Session=Depends(get_db),u=Depends(roles("ADMIN","TRANSPORT_MANAGER"))):
    r=Route(**data.model_dump());db.add(r)
    try:db.commit();db.refresh(r)
    except Exception:db.rollback();raise HTTPException(409,"Could not create route; number may already exist")
    return {"id":r.id}
@app.get("/api/stops")
def stops(db:Session=Depends(get_db),u=Depends(auth)):
    return [{"id":s.id,"name":s.name,"latitude":s.latitude,"longitude":s.longitude,"location":s.location} for s in db.query(Stop).all()]
@app.get("/api/traffic")
def traffic(db:Session=Depends(get_db),u=Depends(auth)):
    return [{"id":x.id,"route_id":x.route_id,"level":x.level,"speed_kmh":x.speed_kmh,"recorded_at":x.recorded_at.isoformat()} for x in db.query(Traffic).limit(500)]
@app.get("/api/reports/passenger-demand.csv")
def export(db:Session=Depends(get_db),u=Depends(auth)):
    out=StringIO(); w=csv.DictWriter(out,fieldnames=["route_id","route_number","route_name","passengers","average_load"]);w.writeheader();w.writerows(demand(db,u));out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=passenger-demand.csv"})
