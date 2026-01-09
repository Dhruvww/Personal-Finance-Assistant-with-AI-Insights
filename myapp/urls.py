from django.urls import path
from . import views

urlpatterns = [
    path('dash', views.dash_board, name="dash"),
    path('index',views.index,name="index"),
    path('future',views.future,name="future"),
    path('profile',views.profile,name="profile"),
    path('',views.sign_in,name="sign_in"),
    path('sign_up',views.sign_up,name="sign_up"),
    path('tables',views.tables,name="tables"),
    path('virtual_reality',views.virtual_reality,name="virtual_reality"),
    path('fetchdata',views.fetchdata,name="fetchdata"),
    path('fetchlogindata',views.fetchlogindata,name="fetchlogindata"),
    path('data',views.data,name="data"),
    path('fetch_inv_data',views.fetch_inv_data,name="fetch_inv_data"),
    path('fetch_loan_data',views.fetch_loan_data,name="fetch_loan_data"),
    path('fetch_income',views.fetch_income,name="fetch_income"),
    path('fetch_expance',views.fetch_expance,name="fetch_expance"),
    path('logout',views.logout,name="logout"),
    path('chart',views.chart,name="chart"),
    path('income_data',views.income_data,name="income_data"),
    path('feedback',views.feedback,name="feedback"),
    # path('send_due_notifications',views.income_chart,name="income_chart"),
    path('billdata',views.billdata,name="billdata"),
    path('mail',views.send_due_notifications,name="send_due_notifications"),
    path('Goal_progress',views.Goal_progress,name="Goal_progress"),
    path('fetch_Goal_data',views.fetch_Goal_data,name="fetch_Goal_data"),
    # path('mark_bill_done/<int:bill_id>/', views.mark_bill_done, name="mark_bill_done"),
    # path('predict_expense_and_goal',views.predict_expense_and_goal,name="predict_expense_and_goal")
]