from django.shortcuts import render, redirect

from django.contrib import auth 
from django.contrib.auth import views as auth_views
from .forms import (
    LoginForm, 
    SignUpForm, 
    TalkForm,
    UsernameChangeForm,
    EmailChangeForm,
    FriendsSearchForm,
    IconChangeForm,
)
from .models import User, Talk
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.urls import reverse_lazy
from django.db.models import Max
from django.db.models.functions import Greatest, Coalesce
from django.views.generic.base import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.list import ListView


def index(request):
    return render(request, "main/index.html")

class IndexView(TemplateView):
    template_name= "main/index.html"
def signup(request):
    if request.method =="GET":
        form = SingUpForm()
    elif request.method =="POST":
        form = SingUpForm(request.POST)

        if form.is_valid():
            form.save()
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]

            user = auth.authenticate(username=username, password=password)

            if user:
                auth.login(request,user)
            return redirect("index")

    context = {"form": form}
    return render(request, "main/signup.html", context)
def login(request):
    return render(request,"main/login.html")

class LoginView(auth_views.LoginView): #継承
    authentication_form = LoginForm
    template_name = "main/login.html"

# @login_required
# def friends(request):
#     friends = User.objects.exclude(id=request.user.id)#自分以外のユーザーを取ってきている 
#     sorted_friends = []
#     for friend in friends:
#         talks = Talk.objects.filter(
#             Q(sender=friend, receiver=request.user)
#             | Q(sender=request.user, receiver=friend)
#         ).order_by("-time")
#         if talks:
#             sorted_friends.append((friend, True, talks[0].time))
#         else:
#             sorted_friends.append((friend, False, None))

#     sorted_friends.sort(key=lambda x: (x[1], x[2]), reverse=True)
#     #request.user=ログインした自分
#     context = {"friends": sorted_friends,}
#     return render(request,"main/friends.html", context)
@login_required #ログインした人しかできないこと
def friends(request):
    friends = User.objects.exclude(id=request.user.id).annotate(
        #項目追加１
        #あるユーザーがsenderであるTalkのtime項目が最大であるDatetime
        #追加条件:あるユーザーがsenderであるTalkのreceiverがログインしているユーザーUser
        sent_talk__time__max=Max(
            "sent_talk__time", filter=Q(sent_talk__receiver=request.user)
        ),
        #項目追加２
        #あるユーザーがreceiverであるTalkのtime項目が最大であるDatetime
        #追加条件:あるユーザーがreceiverであるTalkのsenderが自分自身
        received_talk__time__max=Max(
            "received_talk__time",
            filter=Q(received_talk__sender=request.user),
        ),
        #項目追加３
        #ある人→自分のTalkの最新のdatetimeと、自分→ある人のTalkの最新のdatetimeを比較
        #両方あれば比べられるけど、片方でもNoneの場合、比較できずになってしまう
        time_max=Greatest(
            "sent_talk__time__max", "received_talk__time__max"
        ),
        #項目追加４
        #カッコ内の順にチェックして、最初のNoneでないデータをとることで
        #自分とあるユーザーの二人のTalkの最新のDatetimeを取得できる
        #TalkしたことなければNone
        last_talk_time=Coalesce(
            "time_max", "sent_talk__time__max", "received_talk__time__max"
        ),
    #ここまで項目を追加した上で、最新順にUserを並べ直す
    ).order_by("-last_talk_time").values("id", "username", "last_talk_time")

    context = {"friends": friends}
    return render(request,"main/friends.html", context)

class FriendsView(LoginRequiredMixin,ListView): #ログインしている人しか見れない、継承
    template_name = "main/friends.html"
    paginate_by = 7
    context_object_name = "friends" 
    #context_object_name データベールのデータを取得する時に
    #それをなんという名前でhtmlに表すかを指定
    #デフォルトはqueryset(context_object_nameと書いていなければということ)

    def get_queryset(self): #List Viewなどで一覧表示をするデータを取得
        queryset = User.objects.exclude(id=self.request.user.id).annotate(#自分以外のユーザー
            #項目追加１
            #あるユーザーがsenderであるTalkのtime項目が最大であるDatetime
            #追加条件:あるユーザーがsenderであるTalkのreceiverがログインしているユーザーUser
            sent_talk__time__max=Max(
                "sent_talk__time", filter=Q(sent_talk__receiver=self.request.user)
            ),
            #項目追加２
            #あるユーザーがreceiverであるTalkのtime項目が最大であるDatetime
            #追加条件:あるユーザーがreceiverであるTalkのsenderが自分自身
            received_talk__time__max=Max(
                "received_talk__time",
                filter=Q(received_talk__sender=self.request.user),
            ),
            #項目追加３
            #ある人→自分のTalkの最新のdatetimeと、自分→ある人のTalkの最新のdatetimeを比較
            #両方あれば比べられるけど、片方でもNoneの場合、比較できずになってしまう
            time_max=Greatest(
                "sent_talk__time__max", "received_talk__time__max"
            ),
            #項目追加４
            #カッコ内の順にチェックして、最初のNoneでないデータをとることで
            #自分とあるユーザーの二人のTalkの最新のDatetimeを取得できる
            #TalkしたことなければNone
            last_talk_time=Coalesce(
                "time_max", "sent_talk__time__max", "received_talk__time__max"
            ),
        #ここまで項目を追加した上で、最新順にUserを並べ直す
        ).order_by("-last_talk_time") #values…データに対して絞りを加えている
        form = FriendsSearchForm(self.request.GET)
        if form.is_valid():
            keyword = form.cleaned_data["keyword"]
            if keyword: #文字列が空白どうか
                queryset = queryset.filter(username__icontains=keyword) #icontains:大文字、小文字関係ない
                #文字列が空白ではない場合、querysetが更新される
        return queryset

    def get_context_data(self, **kwargs): 
        context = super().get_context_data(**kwargs)#super:本来だったらやられるべきだった処理
        #get_context_data:List表示など以外でHTMLに渡す情報を取得　get:GET処理の時に実行させる　　post:POST処理の時に実行させる
        form = FriendsSearchForm(self.request.GET)
        if form.is_valid(): #送信情報が間違っていないか確認
            context["keyword"] = form.cleaned_data["keyword"]

        context["form"] = form 
        return context




@login_required
def settings(request):
    return render(request, "main/settings.html")

@login_required
def talk_room(request, user_id):
    friend = User.objects.get(id=user_id)
    talks = Talk.objects.filter(
        Q(sender=request.user, receiver=friend) 
        | Q(sender=friend, receiver=request.user)
    ).order_by("time")
    if request.method == "GET":
        form = TalkForm()
    elif request.method == "POST":
        form = TalkForm(request.POST)
        if form.is_valid():
            new_talk = form.save(commit=False)
            new_talk.sender = request.user
            new_talk.receiver = friend
            new_talk.save() #時間はmodels.pyで自動で表示すると書いているので必要なし。
            return redirect("talk_room", user_id)


    context = {
        "friend": friend,
        "talks": talks,
        "form": form,
    }
    return render(request, "main/talk_room.html", context)

@login_required
def username_change(request):
    if request.method == "GET":
        # instance を指定することで、指定したインスタンスのデータにアクセスできます
        form = UsernameChangeForm(instance=request.user)
    elif request.method == "POST":
        form = UsernameChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            # 保存後、完了ページに遷移します
            return redirect("username_change_done")

    context = {"form": form}
    return render(request, "main/username_change.html", context)


@login_required
def username_change_done(request):
    return render(request, "main/username_change_done.html")

@login_required
def email_change(request):
    if request.method == "GET":
        form = EmailChangeForm(instance=request.user)
    elif request.method == "POST":
        form = EmailChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("email_change_done")

    context = {"form": form}
    return render(request, "main/email_change.html", context)


@login_required
def email_change_done(request):
    return render(request, "main/email_change_done.html")

class PasswordChangeView(auth_views.PasswordChangeView):

    template_name = "main/password_change.html"
    success_url = reverse_lazy("password_change_done")


class PasswordChangeDoneView(auth_views.PasswordChangeDoneView):

    template_name = "main/password_change_done.html"

class LogoutView(auth_views.LogoutView):
    pass

@login_required
def icon_change(request):
    if request.method == "GET":
        form = IconChangeForm(instance=request.user)
    elif request.method == "POST":
        form = IconChangeForm(
            request.POST, request.FILES, instance=request.user
        )
        if form.is_valid():
            form.save()
            return redirect("icon_change_done")

    context = {
        "form": form,
    }
    return render(request, "main/icon_change.html", context)


@login_required
def icon_change_done(request):
    return render(request, "main/icon_change_done.html")