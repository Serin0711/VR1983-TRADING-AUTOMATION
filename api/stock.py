from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates
from app.api.auth import get_current_user
from app.database.collections import tata_collection, wipro_collection,users_collection
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objects as go
from app.models.user import UserCreate, UserInDB

router = APIRouter()

templates = Jinja2Templates(directory="templates")

@router.get("/tata_motors")
async def dashboard(request: Request):
    return templates.TemplateResponse("/tata_motors.html", {"request": request, "title": "TATA MOTORS"})

@router.get("/wipro")
async def dashboard(request: Request):
    return templates.TemplateResponse("wipro.html", {"request": request, "title": "wipro"})

           
@router.get("/api/tata_motors/price_movement")
async def get_price_movement():
    try:
        cursor = tata_collection.find().sort("DATE", 1) 
        processed_data = {
            "dates": [],
            "opens": [],
            "highs": [],
            "lows": [],
            "closes": [],
            "volumes": []
        }
       
        async for doc in cursor:
            try:
                date_str = (doc.get("DATE") or doc.get("DATE ", "")).strip()
                if not date_str:
                    continue
               
                date = datetime.strptime(date_str, "%d-%b-%Y")
                processed_data["dates"].append(date.strftime("%d-%b-%Y"))  
               
                processed_data["opens"].append(float(doc.get("OPEN PRICE") or doc.get("OPEN PRICE ", 0)))
                processed_data["highs"].append(float(doc.get("HIGH PRICE") or doc.get("HIGH PRICE ", 0)))
                processed_data["lows"].append(float(doc.get("LOW PRICE") or doc.get("LOW PRICE ", 0)))
                processed_data["closes"].append(float(doc.get("CLOSE PRICE") or doc.get("CLOSE PRICE ", 0)))
               
                vol_str = (doc.get("Volume") or doc.get("Volume ", "0")).replace(",", "")
                processed_data["volumes"].append(int(vol_str))
               
            except Exception as e:
                print(f"Skipping document due to error: {str(e)}")
                continue
       
        if not processed_data["dates"]:
            raise HTTPException(status_code=404, detail="No valid data found")
       
        return processed_data
   
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
 
         
@router.get("/api/wipro/price_movement")
async def get_price_movement():
    try:
        cursor = wipro_collection.find().sort("DATE", 1)  
        processed_data = {
            "dates": [],
            "opens": [],
            "highs": [],
            "lows": [],
            "closes": [],
            "volumes": []
        }
       
        async for doc in cursor:
            try:
                date_str = (doc.get("DATE") or doc.get("DATE ", "")).strip()
                if not date_str:
                    continue
               
                date = datetime.strptime(date_str, "%d-%b-%Y")
                processed_data["dates"].append(date.strftime("%d-%b-%Y"))  
               
                processed_data["opens"].append(float(doc.get("OPEN PRICE") or doc.get("OPEN PRICE ", 0)))
                processed_data["highs"].append(float(doc.get("HIGH PRICE") or doc.get("HIGH PRICE ", 0)))
                processed_data["lows"].append(float(doc.get("LOW PRICE") or doc.get("LOW PRICE ", 0)))
                processed_data["closes"].append(float(doc.get("CLOSE PRICE") or doc.get("CLOSE PRICE ", 0)))
               
                vol_str = (doc.get("Volume") or doc.get("Volume ", "0")).replace(",", "")
                processed_data["volumes"].append(int(vol_str))
               
            except Exception as e:
                print(f"Skipping document due to error: {str(e)}")
                continue
       
        if not processed_data["dates"]:
            raise HTTPException(status_code=404, detail="No valid data found")
       
        return processed_data
   
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/profile")
async def get_user_profile(current_user: UserInDB = Depends(get_current_user)):
    return {
        "username": current_user.username,
        "email": current_user.email,
        "created_at": current_user.created_at.isoformat() if isinstance(current_user.created_at, datetime) else current_user.created_at
    }
@router.get("/wipro", response_class=HTMLResponse)
def get_chart(request: Request):
    df = pd.read_csv("wipro.csv")
    df = df.rename(columns={
        "DATE ": "Date",
        "OPEN PRICE ": "Open",
        "HIGH PRICE ": "High",
        "LOW PRICE ": "Low",
        "CLOSE PRICE ": "Close"
    })
    df["Date"] = pd.to_datetime(df["Date"], format="%d-%b-%Y")
    for col in ["Open", "High", "Low", "Close"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    fig = go.Figure(data=[go.Candlestick(
        x=df["Date"],
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        increasing_line_color='green',
        decreasing_line_color='red'
    )])
    fig.update_layout(title="Daily Candlestick Chart", xaxis_rangeslider_visible=False)

    graph_json = fig.to_plotly_json()

    return templates.TemplateResponse(
        "wipro.html",
        {"request": request, "graph_json": graph_json}
    )
