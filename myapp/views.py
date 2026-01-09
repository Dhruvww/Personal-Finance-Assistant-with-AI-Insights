from django.shortcuts import render
from .models import LoginTable,InvestmentTable ,LoanTable,IncomeTable,NotificationTable,FeedbackTable,GoalTable,SavingTable,BillTable,Expanse
from pymongo import MongoClient
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import AnonymousUser
from django.http import JsonResponse
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.http import HttpResponse
from django.utils.timezone import now
from django.core.management.base import BaseCommand
from  datetime import date
from django.shortcuts import render ,redirect, get_object_or_404
from .mongo_client import db
from django.conf import settings
from django.shortcuts import render
from django.http import HttpResponse
import os
import pandas as pd
import xgboost as xgb
import pickle
from sklearn.preprocessing import LabelEncoder
from pymongo import MongoClient
from django.conf import settings

# Load XGBoost model
xgb_model_path = 'myapp/saved_models1/model.json'
xgb_model = xgb.Booster()
xgb_model.load_model(xgb_model_path)

# Load pickle model, scaler, and feature names
goal_model_path = "myapp/saved_models1/goal_prediction_model.pkl"
scaler_path = "myapp/saved_models1/scaler.pkl"
feature_names_path = "myapp/saved_models1/feature_names.pkl"

goal_model = pickle.load(open(goal_model_path, "rb"))
scaler = pickle.load(open(scaler_path, "rb"))
feature_names = pickle.load(open(feature_names_path, "rb"))

encoder_category = LabelEncoder()

client = MongoClient(settings.MONGO_URI)
db = client[settings.MONGO_DB_NAME]

def future(request):
    user_name = request.session.get('name')
    if not user_name:
        return HttpResponse("No session data found, please log in.", status=401)

    # === Fetch Data from Collection "1" ===
    collection_main = db["1"]
    main_data = list(collection_main.find({"user_name": user_name}))
    for item in main_data:
        item["_id"] = str(item["_id"])

    # === Prediction from Expense Data ===
    collection1 = db["myapp_expanse_user_data"]
    expense_data = list(collection1.find({"user_name": user_name}, {"_id": 0}))

    expense_predictions = []
    if expense_data:
        df_expense = pd.DataFrame(expense_data)
        try:
            df_expense["date"] = pd.to_datetime(df_expense["date"])
            df_expense["period"] = df_expense["date"].dt.year * 100 + df_expense["date"].dt.month
            df_expense = df_expense.sort_values("date").drop_duplicates(subset=["expense_category"], keep="last")
            df_expense.drop(columns=["date"], inplace=True)

            df_expense["category_encoded"] = encoder_category.fit_transform(df_expense["expense_category"])
            features = ["period", "category_encoded"]
            dmatrix = xgb.DMatrix(df_expense[features])
            predictions = xgb_model.predict(dmatrix)

            for category, prediction in zip(df_expense["category_encoded"].index, predictions):
                expense_predictions.append({
                    "expense_category": expense_data[category]["expense_category"],
                    "predicted_value": round(float(prediction), 2)
                })
        except Exception as e:
            expense_predictions = [{"error": f"Expense prediction error: {str(e)}"}]

    # === Goal Prediction ===
    goal_collection = db["goal_predict_fial"]
    goal_data = list(goal_collection.find({"User_name": user_name}, {"_id": 0}))

    goal_predictions = []
    if goal_data:
        try:
            df_goal = pd.DataFrame(goal_data)
            X = pd.get_dummies(df_goal[["Income", "Goal_Category", "User_name"]],
                               columns=["Goal_Category", "User_name"], drop_first=True)
            for col in feature_names:
                if col not in X.columns:
                    X[col] = 0
            X = X[feature_names]
            X_scaled = scaler.transform(X)
            predictions = goal_model.predict(X_scaled)

            df_goal["PredictedGoalValue"] = predictions[:, 0]
            df_goal["PredictedCompletionTime"] = predictions[:, 1]
            goal_predictions = df_goal.to_dict(orient="records")
        except Exception as e:
            goal_predictions = [{"error": f"Goal prediction error: {str(e)}"}]

    return render(request, "future.html", {
        "data": main_data,
        "user_name": user_name,
        "expense_predictions": expense_predictions,
        "goal_predictions": goal_predictions
    })


#=============================================================================================================
# Create your views here.
def index(request):
    return render(request,'index.html')

def chart(request):
    return render(request,'chart.html')

def dash_board(request):
    user_name = request.session.get('name')
    data = InvestmentTable.objects.filter(user_name=user_name)
    total_income = IncomeTable.objects.filter(user_name=user_name).aggregate(Sum('income'))['income__sum'] or 0
    total_expance = Expanse.objects.filter(user_name=user_name).aggregate(Sum('value'))['value__sum'] or 0
    total_goal = GoalTable.objects.filter(user_name=user_name).aggregate(Sum('goal_amount'))['goal_amount__sum'] or 0
    current_savings = SavingTable.objects.filter(user_name=user_name).aggregate(Sum('s_amount'))['s_amount__sum'] or 0
    total_loan =LoanTable.objects.filter(user_name=user_name).aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
    total_investment = InvestmentTable.objects.filter(user_name=user_name).aggregate(Sum('amount_invested'))['amount_invested__sum'] or 0
    saving = total_income - (total_expance + total_investment + total_goal)
    if total_goal <= 0:
        return render(request, 'dashboard.html', {'progress': "No Goal"})
    expand = total_expance + total_goal + total_loan
    progresss = (expand / total_income) * 100
    progress = int(progresss)
    saving = 100 -  progress
    loan_progress = ()
    expance_per = (total_expance/total_income) *100
    savings_per = int((current_savings/total_income)*100)
    investment_per = int((total_investment/total_income)*100)

    # Goal_progress(total_goal,current_savings)
    # total_income = IncomeTable.objects.filter(user=request.name).aggregate(Sum('income'))['income__sum'] or 0
    return render(request, 'dashboard.html', {'total_income': total_income,'saving':saving,'total_loan':total_loan,'total_goal':total_goal,'total_expance':total_expance,'total_investment':total_investment,'data':data,'total_goal':total_goal,'progress':progress,'expance_per':expance_per,'saving':saving,'savings_per':savings_per,'investment_per':investment_per})


def Goal_progress(request):
    total_goal = GoalTable.objects.aggregate(Sum('goal_amount'))['goal_amount__sum'] or 0
    current_savings = SavingTable.objects.aggregate(Sum('s_amount'))['s_amount__sum'] or 0

    if total_goal <= 0:
        return render(request, 'dashboard.html', {'progress': "No Goal"})

    progresss = (current_savings / total_goal) * 100
    progress = int(progresss)
    print(progress)
    print("123")
    return render(request, 'dashboard.html', {'progress': progress})



def profile(request):
    return render(request,'profile.html')

def sign_up(request):
    return render(request,'sign-up.html')

def sign_in(request):
    return render(request,'sign-in.html')

def feedback(request):
    return render(request,'feedback.html')

def tables(request):
    user_name = request.session.get('name')
    data = InvestmentTable.objects.filter(user_name=user_name)
    loan = LoanTable.objects.filter(user_name=user_name)
    print(user_name)
    income = IncomeTable.objects.filter(user_name=user_name)
    goal = GoalTable.objects.filter(user_name=user_name)
    # expance = ExpanseTable.objects.all()
    bill = BillTable.objects.filter(user_name=user_name)
    # return render(request, 'tables.html',{'data':data,'loan':loan,'income':income,'expance':expance,'bill':bill})
    return render(request, 'tables.html',{'data': data, 'loan': loan, 'income': income,'bill':bill,'goal':goal})
    # return render(request, 'tables.html',{'name': request.session["name"]})

def virtual_reality(request):
    return render(request,'virtual-reality.html')

def data(reqeust):
    return render(reqeust,'data.html')
# insert data
def fetchdata(requset):
    if requset.method == 'POST':
        Name = requset.POST.get("Name")
        Email_id = requset.POST.get("Email_id")
        phone_no = requset.POST.get("Phone_No")
        password = requset.POST.get('Password')
        insertadata = LoginTable(name=Name,email_id=Email_id,phone_no=phone_no,password=password)
        insertadata.save()
        # messages.success(requset,"added successfully !!")
    else:
        pass
    return render(requset,"sign-in.html")

#fetch login data from login table and create session
def fetchlogindata(request):
    if request.method == 'POST':
        name = request.POST.get("Name")
        Email_id = request.POST.get("Email_id")
        Password = request.POST.get("Password")
        print(Password)
        # user = authenticate(request,name=name,password=Password)

        try:
            userdetails = LoginTable.objects.get(email_id=Email_id,password=Password)
            request.session["name"] = userdetails.name
            request.session["email"] = userdetails.email_id
            request.session["phone"] = userdetails.phone_no
            # id = LoanTable.objects.get(login_id)
            # request.session["login_id"] = id.login_id
            # print(id)
            # user = authenticate(request, name=name, password=Password)
            request.session.save()

        except:
            userdetails = None

        if userdetails is not None:
            # login(request,user)
            return render(request,'profile.html',{'name': request.session["name"],'email' : request.session["email"],'phone_no': request.session["phone"]})
        else:
            return render(request,"incorrect Username or pass")
    else:
        pass
        return render(request,'sign-in.html')

from django.contrib import messages

# def send_test_email(request):
def send_due_notifications(request):
    today = now().date()
    due_bills = BillTable.objects.filter(date=today)
    print(due_bills)
    for bill in due_bills:
        send_mail(
            subject="Bill Due:",
            message="Hello",
            from_email="sahildhanani2004@example.com",
            recipient_list=["sahildhanani2004@gmail.com"],
        )
        bill.email_sent = True
        bill.save()

    messages.success(request,"Sent due bill notifications.")

    return render(request,'dashboard.html')
#delete sessioin
def logout(request):
    try:
        del request.session["name"]
        del request.session["phone"]
        del request.session["email"]
    except:
        pass
    return render(request,'sign-in.html')
#fetch investment data
def fetch_inv_data(request):
    if request.method == "POST":
        user_id = request.session.get('name')
        Name = request.POST.get("Loan")
        Amount = request.POST.get("Amount")
        Current_value = request.POST.get("Current")
        insertadata = InvestmentTable(user_name=user_id,type=Name,amount_invested=Amount,current_value=Current_value)
        insertadata.save()
    else:
        pass
    return render(request,"data.html")


# fetch loan data
def fetch_loan_data(request):

    if request.method == "POST":
        user_id = request.session.get('name')
        Name = request.POST.get("Loan")
        Amount = request.POST.get("amount")
        Duration = request.POST.get("date")
        installment = request.POST.get("loan_installment")
        rate =  request.POST.get("loan_installment_rate")
        insertdata = LoanTable(user_name=user_id,loan_name=Name,loan_amount=Amount,loan_duration=Duration,loan_installment=installment,loan_interest_rate=rate)
        insertdata.save()
    else:
        pass
    return render(request,"data.html")

#fetch_income
def fetch_income(request):
    if request.method == "POST":
        user_id = request.session.get('name')
        name = request.POST.get("name")
        income = request.POST.get("income")
        description = request.POST.get("description")
        insertdata = IncomeTable(user_name=user_id,type=name,income=income,description=description)
        insertdata.save()
    else:
        pass
    return render(request,"data.html")
#fetch_expance
def fetch_expance(request):
    collection = db["myapp_expanse_user_data"]
    if request.method == "POST":
        user_id = request.session.get('login_id')
        user_name =  request.session.get('name')
        income = IncomeTable.objects.filter(login_id=user_id).aggregate(Sum('income'))['income__sum'] or 0
        max_expense = request.POST.get("max")
        expense_name = request.POST.get("mname")
        value = request.POST.get("value")
        expense_category = request.POST.get("category")
        insertdata = myapp_expanse_user_data(user_id=user_id,user_name=user_name,income=income,max_expanse=max_expense,expense_name=expense_name,value=value,expanse_category=expense_category)
        insertdata.save()
    else:
        pass
    return render(request,"data.html")

def income_data(request):
    # Filter income data for the logged-in user
    income_entries = Income.objects.filter(user=request.login_id).order_by('date')
    data = {
        "dates": [entry.date.strftime('%Y-%m-%d') for entry in income_entries],
        "income": [entry.income for entry in income_entries],
    }
    return JsonResponse(data)

#feedback
def feedback(request):
    if request.method == "POST":
        name = request.POST.get("name")
        rating = request.POST.get("type")
        description  = request.POST.get("message")
        insertdata = FeedbackTable(name=name,rating=rating,description=description)
        insertdata.save()
    else:
        pass
    return render(request,"feedback.html")

#bill
def billdata(request):
    if request.method == "POST":
        user_id = request.session.get('name')
        name = request.POST.get("bill")
        amount = request.POST.get("Amount")
        date = request.POST.get("date")
        email = request.POST.get("Email")
        insertdataa = BillTable(user_name=user_id, name=name, amount=amount, date=date, email=email)
        insertdataa.save()

    return render(request, "data.html")


def fetch_Goal_data(request):
    if request.method == 'POST':
        user_id = request.session.get('name')
        name = request.POST.get("Goal")
        amount = request.POST.get("Amount")
        description = request.POST.get("Desc")
        insertdaata  = GoalTable(user_name=user_id,goal_name=name,goal_amount=amount,goal_description=description)
        insertdaata.save()
    else:
        pass
    return render(request,"data.html")


# def mark_bill_done(request, login_id):
#     bill = get_object_or_404(billdata, id=login_id)
#     bill.status = 'Done'
#     bill.save()
#
#     return redirect('dashboard')

