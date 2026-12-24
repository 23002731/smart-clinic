"""Forecast and alert rules for the Smart Clinic prototype.

This module mirrors the rules implemented in index.html so the Python port
stays in parity with the clickable prototype:

- Supplier lead time: 10 days (index.html: ``const LEAD=10``)
- Forecast: each of the next 4 weeks blends a weighted moving average of the
  last 6 weeks of dispensing (recent weeks count more) with the number of
  patients booked to collect, 50/50 (index.html: ``wma`` and ``m.fc``)
- Days of stock: floor((stock + ordered) / (next week's forecast / 7))
- Alerts: red "Order now" under 14 days, amber "Order soon" at 14-28 days,
  otherwise "Enough stock" (index.html: ``stat``)
- Reorder advice: cover 1.5x the 4-week forecast minus stock on hand and on
  order, rounded up to packs of 10 (index.html: ``reorder``)
- Accuracy: hide the last 4 weeks of history, predict them with the weighted
  average of the 8 weeks before, and report mean absolute percentage error.

Rounding follows JavaScript's Math.round (half away from zero for the values
used here) so numeric results match the prototype exactly.
"""

import math

LEAD_DAYS = 10          # supplier lead time in days
RED_DAYS = 14           # under this many days: order now
AMBER_DAYS = 28         # under this many days: order soon
WMA_WEEKS = 6           # weeks of history feeding the weighted average
FORECAST_WEEKS = 4      # weeks forecast ahead (2 to 4 weeks ahead)
BLEND_WEIGHT = 0.5      # share of the weighted average vs booked collections
ORDER_MULTIPLIER = 1.5  # reorder covers 1.5x the 4-week forecast
PACK_SIZE = 10          # orders are rounded up to packs of 10

RED = "red"
AMBER = "amber"
OK = "ok"


def js_round(value):
    """Round like JavaScript's Math.round (half up, toward +infinity)."""
    return math.floor(value + 0.5)


def weighted_moving_average(history):
    """Weighted average of the last WMA_WEEKS values; recent weeks count more.

    Mirrors index.html: ``const wma=a=>{const s=a.slice(-6);let t=0,w=0;
    s.forEach((v,i)=>{t+=v*(i+1);w+=i+1});return t/w}``
    """
    recent = history[-WMA_WEEKS:]
    total = 0.0
    weight = 0
    for index, value in enumerate(recent):
        total += value * (index + 1)
        weight += index + 1
    return total / weight


def forecast_weeks(history, booked):
    """Forecast the next weeks: 50/50 blend of weighted average and bookings.

    Mirrors index.html: ``const w=wma(m.hist);m.fc=m.booked.map(b=>
    Math.round(.5*w+.5*b))``
    """
    average = weighted_moving_average(history)
    return [js_round(BLEND_WEIGHT * average + BLEND_WEIGHT * b) for b in booked]


def days_of_stock(stock, ordered, forecast):
    """Whole days the medicine lasts at next week's forecast rate.

    Mirrors index.html: ``const days=m=>Math.floor((m.stock+m.ordered)/(m.fc[0]/7))``
    """
    return math.floor((stock + ordered) / (forecast[0] / 7))


def stock_status(days):
    """Alert level and label for a number of days of stock.

    Mirrors index.html: ``const stat=m=>{const d=days(m);return d<14?
    ['c-red','Order now']:d<28?['c-amb','Order soon']:['c-ok','Enough stock']}``
    """
    if days < RED_DAYS:
        return RED, "Order now"
    if days < AMBER_DAYS:
        return AMBER, "Order soon"
    return OK, "Enough stock"


def reorder_quantity(forecast, stock, ordered):
    """Packs to order: 1.5x the 4-week forecast minus holdings, in packs of 10.

    Mirrors index.html: ``const reorder=m=>Math.max(0,Math.ceil((m.fc.reduce(
    (a,b)=>a+b,0)*1.5-m.stock-m.ordered)/10)*10)``
    """
    need = ORDER_MULTIPLIER * sum(forecast) - stock - ordered
    return max(0, math.ceil(need / PACK_SIZE) * PACK_SIZE)


def forecast_error(history):
    """Mean absolute percentage error of the holdout test on history.

    Mirrors index.html: hide the last 4 weeks, predict them with the weighted
    average of the 8 weeks before, and average the absolute percentage errors.
    """
    hidden = history[-4:]
    prediction = weighted_moving_average(history[:-4])
    errors = [abs(actual - prediction) / actual for actual in hidden]
    return sum(errors) / len(errors)


def medicine_alert(stock, ordered, history, booked):
    """Full alert picture for one medicine, as shown on the dashboard."""
    forecast = forecast_weeks(history, booked)
    days = days_of_stock(stock, ordered, forecast)
    level, label = stock_status(days)
    return {
        "forecast": forecast,
        "days": days,
        "level": level,
        "label": label,
        "reorder": reorder_quantity(forecast, stock, ordered),
        "lead_days": LEAD_DAYS,
    }