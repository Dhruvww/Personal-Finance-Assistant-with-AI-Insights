from django.contrib import admin
from .models import LoginTable,NotificationTable,FeedbackTable,Expanse_pridict,SavingTable
from .models import GoalTable,IncomeTable,LoanTable,InvestmentTable,Ex_Pridict
# Register your models here.

class showEx_Pridict(admin.ModelAdmin):
    list_display = ['user_id','user_name','expense_category','predicted_expense','prediction_month']

class showGoalTable(admin.ModelAdmin):
    list_display = ['goal_id','goal_id','user_id','goal_name','goal_amount','goal_description','goal_status']

class showLogin(admin.ModelAdmin):
    list_display = ['login_id','name','email_id','phone_no','password']

class shoNotification(admin.ModelAdmin):
    list_display = ['n_id','login_id','message','type']

class showFeedback(admin.ModelAdmin):
    list_display = ['feedback_id','user_id','rating','description']

class showExpanse_pridict(admin.ModelAdmin):
    list_display = ['user_id','user_name','expense_name','income','max_expanse','value','expanse_category','date']

admin.site.register(LoginTable,showLogin)
admin.site.register(NotificationTable,shoNotification)
admin.site.register(FeedbackTable,showFeedback)
admin.site.register(Expanse_pridict,showExpanse_pridict)
admin.site.register(SavingTable)
admin.site.register(GoalTable,showGoalTable)
admin.site.register(IncomeTable)
admin.site.register(LoanTable)
admin.site.register(InvestmentTable)
admin.site.register(Ex_Pridict,showEx_Pridict)