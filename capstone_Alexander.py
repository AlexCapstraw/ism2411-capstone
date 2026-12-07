"""
ISM2411 Capstone — IT Help Desk Tickets Analysis
Author: Alexander Capstraw
Date:   12/6/2026

Business Questions:
  1. Which IT help desk categories have the longest average time to resolve?
  2. Which support channel such as Phone, Email, and chats has the highest
     average customer satisfaction rating, and does faster ticket resolution
     correspond with higher satisfaction?
  3. Which days of the week receive the most IT support tickets, and how does
     ticket volume relate to the total amount billed to clients in the end?

# AI USE: Debugger (Ai was used to help debug the code and find errors in the code in multiple different exercises. Ai also assisted in recomending ways to improve the visual of the project in multiple areas and make it easier for a reader to understand and interprate.)
"""


import pandas as pd

#  1.
df = pd.read_csv("data/capstone_it_helpdesk.csv")
print("Raw shape:", df.shape)

#  2.
# Standardize column names so they are easy to type
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Remove exact duplicate rows so no ticket is counted or billed twice
df = df.drop_duplicates()

# Parse dates. Some are typed other ways (03/14/2025, April 4 2025).
# Junk (TBD, pending) and blanks become NaT. The rows are kept because
# their hours and billing are still usable.
df["opened_date"] = pd.to_datetime(df["opened_date"], format="mixed", errors="coerce")

# Money is text like "-$1,299.00": remove "$" and "," then convert
df["billed_amount"] = df["billed_amount"].str.replace(r"[$,]", "", regex=True).astype(float)

# Fix category capitals and spaces, then the two misspellings
df["category"] = df["category"].str.strip().str.title()
df["category"] = df["category"].replace({"Netwrok": "Network", "Hard Ware": "Hardware"})

# 9999 hours is a placeholder, not a real repair time. Blank out the value
# but keep the ticket.
df["resolution_hours"] = df["resolution_hours"].mask(df["resolution_hours"] == 9999)

# Label missing channels instead of guessing which one was used
df["channel"] = df["channel"].fillna("Unknown")

# Missing satisfaction stays blank: filling it would invent survey answers

#  3. CHECKS
print("Clean shape:", df.shape)
print(df["category"].value_counts())
print(df.isnull().sum())
print(df.describe())

#  3
import matplotlib.pyplot as plt

# Question 1: Which categories have the longest average resolution time?
q1 = df.groupby("category")["resolution_hours"].mean().sort_values(ascending=False)
print(q1.round(1))

plt.figure(figsize=(9, 5))
q1.plot(kind="bar")
plt.title("Average Resolution Time by Category")
plt.xlabel("Ticket category")
plt.ylabel("Average resolution time (hours)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/q1_resolution_by_category.png", dpi=150, bbox_inches="tight")
plt.close()
# Finding: Security, hardwhere, and network by far take the longest time to resolve with security being the longest, with some of them taking over 10 times as long to complete as other tasks such as password reset.

# Question 2: Which channel has the highest satisfaction, and does faster
# resolution go with higher satisfaction?
known = df[df["channel"] != "Unknown"]
q2a = known.groupby("channel")["satisfaction"].mean().sort_values(ascending=False)
q2b = df.groupby("satisfaction")["resolution_hours"].mean()
q2b.index = q2b.index.astype(int)
print(q2a.round(2))
print(q2b.round(1))

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 5))
q2a.plot(kind="bar", ax=left, rot=0)
left.set_title("Average Satisfaction by Channel")
left.set_xlabel("Support channel")
left.set_ylabel("Average rating (1-5)")
q2b.plot(kind="bar", ax=right, rot=0)
right.set_title("Average Resolution Time by Rating")
right.set_xlabel("Satisfaction rating (1-5)")
right.set_ylabel("Average resolution time (hours)")
plt.tight_layout()
plt.savefig("charts/q2_satisfaction.png", dpi=150, bbox_inches="tight")
plt.close()
# Finding: Through the 4 different support channels, customers generally have the same satisfaction rating, but when it comes to the time, it varies significantly. As the amount of time it takes to resolve increases, the more the likelyhood of the costomer having a negitive experience also increases as the data shows.

# Question 3: Which weekdays get the most tickets, and how does that relate
# to the total billed? Net billing: negative amounts are subtracted.
# Tickets without a readable date are left out.
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
df["weekday"] = df["opened_date"].dt.day_name()
q3 = df.groupby("weekday").agg(
    tickets=("ticket_id", "count"), net_billed=("billed_amount", "sum")
).reindex(days)
print(q3.round(2))

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 5))
q3["tickets"].plot(kind="bar", ax=left)
left.set_title("Tickets Opened by Weekday")
left.set_xlabel("Day of week")
left.set_ylabel("Number of tickets")
q3["net_billed"].plot(kind="bar", ax=right)
right.set_title("Net Amount Billed by Weekday")
right.set_xlabel("Day of week")
right.set_ylabel("Net billed ($)")
plt.tight_layout()
plt.savefig("charts/q3_weekday.png", dpi=150, bbox_inches="tight")
plt.close()
# Finding:The data shows that on all of the weekdays, the amount of tickets oppened is higher then the number of tickets opened on the weekends. As well, during the weekdays, the number of tickets opened dirrectly corrilates the same amount billed each day. This is different to the weekend where there is less tickets opened but a paportionally larger amount billed in the ration of tickets opened to billed compaired to the weekdays showing increased efficency in the weekends.


df.to_csv("data/clean_data.csv", index=False)
print("Clean data saved to data/clean_data.csv")
