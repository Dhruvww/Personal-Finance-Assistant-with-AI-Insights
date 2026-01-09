from django.db import models
from django.utils import timezone

# Create your models here.
# LOGIN_TABLE


class LoginTable(models.Model):
    login_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=30, null=False)
    email_id = models.EmailField(max_length=30, unique=True, null=False)
    phone_no = models.BigIntegerField(null=False)
    password = models.CharField(max_length=20, null=False)

    def __str__(self):
        return self.name

#NOTIFICATION_TABLE
class NotificationTable(models.Model):
    n_id = models.AutoField(primary_key=True)
    login_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    message = models.CharField(max_length=15, null=False)
    type = models.CharField(max_length=15, blank=True)

# Feedback Table
class FeedbackTable(models.Model):
    feedback_id = models.AutoField(primary_key=True)
    user_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    name = models.CharField(max_length=20,null=True)
    rating = models.IntegerField(null=False)
    description = models.CharField(max_length=20,blank=True)

#insert predict data of expance for particular user----show pridictions data
class Ex_Pridict(models.Model):
    user_id = models.IntegerField()
    user_name = models.CharField(max_length=50)
    expense_category = models.CharField(max_length=50)
    predicted_expense = models.BigIntegerField()
    prediction_month = models.DateField()

#user expanse pridict data collect-----collect data to give model====not need
class Expanse_pridict(models.Model):
    # id = models.BigIntegerField()
    CATEGORY_CHOICES = [
        ('coffee', 'Coffee'),
        ('taxi', 'Taxi'),
        ('dinner', 'Dinner'),
        ('gym', 'Gym'),
        ('rent', 'Rent'),
        ('grocery shopping', 'Grocery Shopping'),
        ('cab fare', 'Cab Fare'),
        ('washing machine repair', 'Washing Machine Repair'),
        ('other', 'Other'),
    ]
    date = models.DateField(default=timezone.now)
    user_id = models.IntegerField()
    user_name = models.ForeignKey(LoginTable, on_delete=models.SET_NULL, null=True)
    income = models.IntegerField(null=True)
    max_expanse = models.IntegerField(null=True)
    expense_name = models.CharField(max_length=50,null=True)
    value = models.IntegerField(null=True)
    expanse_category = models.CharField(max_length=70, choices=CATEGORY_CHOICES, default='other')

    # def __str__(self):
    #     return f"{self.user.name} - {self.expense_name} - {self.expense_value}"

#INVESTMENT_TABLE
class InvestmentTable(models.Model):
    user_name = models.CharField(max_length=30, null=True)
    i_id = models.AutoField(primary_key=True)
    login_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    type = models.CharField(max_length=20, blank=True)
    amount_invested = models.BigIntegerField(null=False)
    current_value = models.BigIntegerField(blank=True, null=True)
    risk_level = models.IntegerField(blank=True, null=True)
    expected_return = models.BigIntegerField(blank=True,null=False)


#LOAN_TABLE
class LoanTable(models.Model):
    loan_id = models.AutoField(primary_key=True)
    login_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    user_name = models.CharField(max_length=30,null=True)
    loan_name = models.CharField(max_length=20, blank=True)
    loan_amount = models.BigIntegerField()
    loan_status = models.CharField(max_length=20, blank=True)
    loan_duration = models.IntegerField(blank=True, null=True)
    loan_installment = models.BigIntegerField(null=False)
    loan_interest_rate = models.FloatField(null=False)

# INCOME_TABLE
class IncomeTable(models.Model):
    # in_id = models.AutoField()
    user_name = models.CharField(max_length=30, null=True)
    login_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    type = models.CharField(max_length=100,blank=True)
    income = models.BigIntegerField(null=False)
    description = models.CharField(max_length=40, blank=True)
    date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.login_id.name} - {self.income}"

# GOAL_TABLE
class GoalTable(models.Model):
    goal_id = models.AutoField(primary_key=True)
    user_name = models.CharField(max_length=30, null=True)
    user_id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    goal_name = models.CharField(max_length=15, blank=True)
    goal_amount = models.BigIntegerField(null=False)
    goal_description = models.CharField(max_length=20, blank=True)
    goal_status = models.CharField(max_length=15, blank=True)

#SAVING_TABLE
class SavingTable(models.Model):
    user_name = models.CharField(max_length=30, null=True)
    S_id = models.AutoField(primary_key=True)
    s_name = models.CharField(max_length=100, null=True, blank=True)
    s_amount = models.BigIntegerField()
    due_date = models.DateTimeField(default=timezone.now)

#bill
class BillTable(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Done', 'Done'),
    ]
    Id = models.ForeignKey(LoginTable, on_delete=models.SET_NULL,null=True)
    user_name = models.CharField(max_length=30, null=True)
    name = models.CharField(max_length=15, blank=True)
    amount = models.BigIntegerField(null=False)
    date = models.DateTimeField(default=timezone.now)
    email = models.EmailField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return self.bill_name

#pri_user----------final
class Expanse(models.Model):
    # id = models.BigIntegerField()
    CATEGORY_CHOICES = [
        ('coffee', 'Coffee'),
        ('taxi', 'Taxi'),
        ('dinner', 'Dinner'),
        ('gym', 'Gym'),
        ('rent', 'Rent'),
        ('grocery shopping', 'Grocery Shopping'),
        ('cab fare', 'Cab Fare'),
        ('washing machine repair', 'Washing Machine Repair'),
        ('other', 'Other'),
    ]
    date = models.DateField(default=timezone.now)
    user_id = models.ForeignKey(LoginTable, on_delete=models.CASCADE)
    user_name = models.CharField(max_length=20,null=True)
    income = models.IntegerField(null=True)
    max_expanse = models.IntegerField(null=True)
    expense_name = models.CharField(max_length=50,null=True)
    value = models.IntegerField(null=True)
    expanse_category = models.CharField(max_length=70, choices=CATEGORY_CHOICES, default='other')

