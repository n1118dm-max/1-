from django.shortcuts import render, redirect, get_object_or_404
from .models import Goal, Step
from django.contrib.auth.models import User
import re
from django.contrib.auth import authenticate, login
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
import json
from django.utils import timezone
import random
from django.db.models import Count, Q

MAX_GOALS = 3
CHEER_MESSAGES = [
    'シンプルに。今日の一歩だけに集中しよう。',
    'うまくいかない日も、進まない日も。そこから1%進めたら、それで十分✨',
    '「始める」って決めた時点で、もう半分成功してるも同然🎯',
    '1個進んだ。1個分かった。1個できた。その「1」が全部、君の力💪',
    '疲れた時は、それだけ頑張っている証。休むのも、目標への道の一部🌱',
    '今日の1%が、明日の力に変わる。その繰り返しが、大きな目標になっていく🌲',
    'ゆっくり進むのは弱いんじゃなくて、土台を丁寧に積んでるってことだよ⚖️',
    '今日できたことを、明日の自分が褒めてくれる。その積み重ねだよ💡',
    '毎日が新しいチャレンジ。今日も一歩進もう🌙',
    '小さな一歩の積み重ねが、大きな力になる。今日も頑張ろう！',
    '誰かの真似じゃなく、あなただけの一歩を進もう。',
    'あなたのペースで大丈夫。小さな成功の積み重ねを楽しんで！',
    'できた！その気持ちが一番大事。継続は力なり！',
    'ほんの少しでも、昨日の自分から前進できたら十分👏',
    '小さなできた！を大切にしよう✨',
]

@login_required
def home(request):
    goal = Goal.objects.filter(user=request.user,is_active=True, is_completed=False).first()

    if goal:
        steps = Step.objects.filter(goal=goal)
        next_step = steps.filter(is_completed=False).order_by('difficulty', 'id').first()
        completed_steps = steps.filter(is_completed=True).count()
        total_steps = steps.count()
    else:
        next_step = None
        completed_steps = 0
        total_steps = 0

    return render(
        request,
        'core/home.html',
        {
            'goal': goal,
            'next_step': next_step,
            'completed_steps': completed_steps,
            'total_steps': total_steps,
            'cheer': random.choice(CHEER_MESSAGES),
        }
    )

    def step_complete(request):
        goal = Goal.objects.first()

        if goal:
            step = Step.objects.filter(
                goal=goal,
                is_completed=False
            ).order_by('difficulty', 'id').first()

            if step:
                step.is_completed = True
                step.save()

        return redirect('home')

@login_required
def goal_add(request):
    draft = None
    draft_id = request.session.get('draft_goal_id')
    if draft_id:
        draft = Goal.objects.filter(user=request.user, id=draft_id).first()
        if draft and Step.objects.filter(goal=draft).exists():
            draft = None

    others = Goal.objects.filter(user=request.user, is_completed=False)
    if draft:
        others = others.exclude(id=draft.id)
    limit_reached = others.count() >= MAX_GOALS

    if request.method == 'POST':
        if limit_reached:
            return redirect('goal_add')

        title = request.POST.get('title')
        description = request.POST.get('description')

        if draft:
            draft.title = title
            draft.description = description
            draft.save()
            goal = draft
        else:
            user = User.objects.first()
            if user is None:
                user = User.objects.create_user(
                    username='testuser',
                    password='testpass'
                )
            goal = Goal.objects.create(
                title=title,
                description=description,
                user=request.user
            )

        request.session['draft_goal_id'] = goal.id
        return redirect('step_add')

    initial = draft if request.GET.get('back') else None
    return render(request, 'core/goal_add.html', {
        'draft': initial,
        'limit_reached': limit_reached,
    })

@login_required
def step_add(request):
    goal = Goal.objects.filter(user=request.user, id=request.session.get('draft_goal_id')).first() \
           or Goal.objects.filter(user=request.user).order_by('-id').first()   

    if request.method == 'POST':
        steps_json = request.POST.get('steps_json')   
        if steps_json:                                
            for s in json.loads(steps_json):          
                text = str(s.get('text', '')).strip()
                if text:
                    Step.objects.create(goal=goal, content=text, difficulty=int(s.get('level', 1)))
            Goal.objects.filter(user=request.user, is_active=True).update(is_active=False)   
            goal.is_active = True                                          
            goal.save()
            request.session.pop('draft_goal_id', None)                                                   
            messages.success(request, '目標を登録しました！', extra_tags='goal_registered')   
            return redirect('home') 
        content = request.POST.get('content')
        difficulty = request.POST.get('difficulty')
        action = request.POST.get('action')

        if content:
            Step.objects.create(
                goal=goal,
                content=content,
                difficulty=difficulty
            )

        if action == 'add':
            steps = Step.objects.filter(goal=goal)
            return render(
                request,
                'core/step_add.html',
                {'steps': steps, 'goal': goal}
            )

        return redirect('home')

    steps = Step.objects.filter(goal=goal)

    return render(
        request,
        'core/step_add.html',
        {'steps': steps, 'goal': goal}
    )

@login_required
def step_complete(request):
    goal = Goal.objects.filter(user=request.user, is_active=True, is_completed=False).first()

    if goal:
        step = Step.objects.filter(
            goal=goal,
            is_completed=False
        ).first()

        if step:
            step.is_completed = True
            step.completed_at = timezone.now()
            step.save()

        remaining_steps = Step.objects.filter(
            goal=goal,
            is_completed=False
        ).exists()

        if not remaining_steps:
            goal.is_completed = True
            goal.completed_at = timezone.now()
            goal.save()
            return redirect('goal_complete')

    return redirect('home')

@login_required
def goal_complete(request):
    goal = Goal.objects.filter(user=request.user, is_completed=True).order_by('-completed_at').first()

    if not goal:
        return redirect('home')

    saved = False                                          
    if request.method == 'POST':                           
        goal.memo = request.POST.get('memo', '')           
        goal.save()                                        
        saved = True   

    steps = Step.objects.filter(goal=goal, is_completed=True).order_by('difficulty', 'id')

    other_goals = (
        Goal.objects.filter(user=request.user, is_completed=False)
        .annotate(
            step_total=Count('step'),
            step_done=Count('step', filter=Q(step__is_completed=True)),
        )
        .filter(step_total__gt=0)
    )
    return render(request, 'core/goal_complete.html', {
        'goal': goal,
        'steps': steps,
        'saved': saved,
        'other_goals': other_goals,
    })
@login_required
def goal_done_detail(request, goal_id):
    goal = get_object_or_404(Goal, user=request.user, id=goal_id, is_completed=True)
    steps = list(Step.objects.filter(goal=goal).order_by('difficulty', 'id'))
    for s in steps:
        s.stars = '★' * int(s.difficulty)
    return render(request, 'core/goal_done_detail.html', {
        'goal': goal,
        'steps': steps,
    })

@login_required
def goal_edit(request, goal_id):
    goal = get_object_or_404(Goal, user=request.user, id=goal_id)
    steps = goal.step_set.all().order_by('difficulty', 'id')

    if request.method == 'POST':
        goal.title = request.POST.get('title')
        goal.description = request.POST.get('description')
        goal.save()

        for step in steps:
            step.content = request.POST.get(f'content_{step.id}')
            step.difficulty = int(request.POST.get(f'difficulty_{step.id}'))
            step.save()

        return redirect('mypage')

    return render(
        request,
        'core/goal_edit.html',
        {
            'goal': goal,
            'steps': steps,
        }
    )

@login_required
def mypage(request):
    goals = Goal.objects.filter(user=request.user, is_completed=False)
    return render(request, 'core/mypage.html', {
        'active_goal': goals.filter(is_active=True).first(),
        'other_goals': goals.filter(is_active=False),
    })

@login_required
def goal_activate(request, goal_id):
    if request.method == 'POST':
        Goal.objects.filter(user=request.user, is_active=True).update(is_active=False)  
        goal = get_object_or_404(Goal, user=request.user, id=goal_id)
        goal.is_active = True
        goal.save()
        if request.POST.get('next') == 'home':
            return redirect('home')
    return redirect('mypage')   

@login_required
def goal_delete(request, goal_id):
    if request.method == 'POST':
        get_object_or_404(Goal, user=request.user, id=goal_id).delete()
    return redirect('mypage')

def register_view(request):
    errors = {}                                   
    username = ''
    email = ''

    if request.method == 'POST':                  
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        if not username:
            errors['username'] = 'ユーザーネームを入力してください'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'このユーザーネームはすでに使われています'

        try:
            validate_email(email)
            if User.objects.filter(email=email).exists():
                errors['email'] = 'このメールアドレスはすでに登録されています'
        except ValidationError:
            errors['email'] = '有効なメールアドレスを入力してください'

        ok = (len(password) >= 8 and password.isascii()
              and re.search(r'[A-Za-z]', password) and re.search(r'[0-9]', password))
        if not ok:
            errors['password'] = 'パスワードは半角英数字を含む8文字以上で設定してください'
        if password != password2:
            errors['password2'] = 'パスワードが一致していません'

        if not errors:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('home')

    return render(request, 'core/register.html', {
        'errors': errors,
        'username': username,
        'email': email,
    })
@login_required
def mypage_settings(request):
    return render(request, 'core/mypage_settings.html')

def login_view(request):
    email = ''
    email_error = ''
    password_error = ''

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        user_obj = User.objects.filter(email=email).first()

        if user_obj is None:
            email_error = 'メールアドレスが正しくありません'
        else:
            user = authenticate(request, username=user_obj.username, password=password)
            if user is None:
                password_error = 'パスワードが正しくありません'
            else:
                login(request, user)
                return redirect('home')

    return render(request, 'core/login.html', {
        'email': email,
        'email_error': email_error,
        'password_error': password_error,
    })
@login_required
def change_username(request):
    error = ''
    if request.method == 'POST':
        new = request.POST.get('new_username', '').strip()
        if not new:
            error = '新しいユーザー名を入力してください'
        elif User.objects.filter(username=new).exclude(id=request.user.id).exists():
            error = 'このユーザー名はすでに使われています'
        else:
            request.user.username = new
            request.user.save()
            messages.success(request, 'ユーザー名を変更しました')
            return redirect('mypage_settings')

    return render(request, 'core/change_username.html', {'error': error})

@login_required
def change_email(request):
    error = ''
    if request.method == 'POST':
        new = request.POST.get('new_email', '').strip()
        try:
            validate_email(new)
            if User.objects.filter(email=new).exclude(id=request.user.id).exists():
                error = 'このメールアドレスはすでに登録されています'
        except ValidationError:
            error = '有効なメールアドレスを入力してください'

        if not error:
            request.user.email = new
            request.user.save()
            messages.success(request, 'メールアドレスを変更しました')
            return redirect('mypage_settings')

    return render(request, 'core/change_email.html', {'error': error})

@login_required
def change_password(request):
    errors = {}
    if request.method == 'POST':
        current = request.POST.get('current_password', '')
        new = request.POST.get('new_password', '')
        new2 = request.POST.get('new_password2', '')

        if not request.user.check_password(current):
            errors['current'] = '現在のパスワードが正しくありません'

        ok = (len(new) >= 8 and new.isascii()
              and re.search(r'[A-Za-z]', new) and re.search(r'[0-9]', new))
        if not ok:
            errors['new'] = 'パスワードは半角英数字を含む8文字以上で設定してください'
        if new != new2:
            errors['new2'] = 'パスワードが一致していません'

        if not errors:
            request.user.set_password(new)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'パスワードを変更しました')
            return redirect('mypage_settings')

    return render(request, 'core/change_password.html', {'errors': errors})
@login_required
def mypage_done(request):
    goals = Goal.objects.filter(user=request.user, is_completed=True).order_by('-completed_at')
    return render(request, 'core/mypage_done.html', {'goals': goals})

def portfolio(request):
    return render(request, 'core/portfolio.html')

def password_reset_request(request):
    error = ''
    email = ''
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(email=email).first()
        if user is None:
            error = 'このメールアドレスは登録されていません'
        else:
            request.session['reset_user_id'] = user.id
            return redirect('password_reset_set')
    return render(request, 'core/password_reset.html', {'error': error, 'email': email})


def password_reset_set(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('password_reset')
    user = get_object_or_404(User, id=user_id)

    errors = {}
    if request.method == 'POST':
        new = request.POST.get('new_password', '')
        new2 = request.POST.get('new_password2', '')

        ok = (len(new) >= 8 and new.isascii()
              and re.search(r'[A-Za-z]', new) and re.search(r'[0-9]', new))
        if not ok:
            errors['new'] = 'パスワードは半角英数字を含む8文字以上で設定してください'
        if new != new2:
            errors['new2'] = 'パスワードが一致していません'

        if not errors:
            user.set_password(new)
            user.save()
            request.session.pop('reset_user_id', None)
            return redirect('login')

    return render(request, 'core/password_reset_set.html', {'errors': errors})    






        
