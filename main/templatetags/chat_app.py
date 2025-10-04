from datetime import timedelta

from django import template
from django.utils import timezone
from django.utils.translation import gettext, ngettext

register = template.Library()

@register.filter
def elapsed_time(dt):
    if not dt:
        return None
    #一回も話したことない場合何も書かない

    #何日前かを表す
    delta = timezone.now() - dt

    zero = timedelta()
    one_hour = timedelta(hours=1)
    one_day = timedelta(days=1)
    one_week = timedelta(days=7)

    #未来の時刻はエラーにする
    if delta < zero:
        raise ValueError("未来の時刻です。")

    # if delta < one_hour:    # 経過時間が１時間以内の時
    #     return f"{delta.seconds // 60}分前"
    # elif delta < one_day:   #経過時間が１日以内の時
    #     return f"{delta.seconds // 3600}時間前"
    # elif delta < one_week:  #経過時間が1週間以内の時
    #     return f"{delta.days}日前"
    # else:
    #     return "１週間以上前"


    if delta < one_hour:  # 経過時間が 1 時間以内のとき
        minutes = delta.seconds // 60
        return ngettext("%d minute ago", "%d minutes ago", minutes) % minutes
    elif delta < one_day:  # 経過時間が 1 日以内のとき
        hours = delta.seconds // 3600
        return ngettext("%d hour ago", "%d hours ago", hours) % hours
    elif delta < one_week:  # 経過時間が 1 週間以内のとき
        return ngettext("%d day ago", "%d days ago", delta.days) % delta.days
    else:
        return gettext("more than 1 week")

