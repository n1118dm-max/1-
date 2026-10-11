from django.shortcuts import render, redirect, get_object_or_404
from .models import Goal, Step
from django.contrib.auth.models import User

# Create your views here.

def home(request):
    goal = Goal.objects.first()

    if goal:
        steps = Step.objects.filter(goal=goal)
        next_step = steps.filter(is_completed=False).first()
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
        }
    )

    def step_complete(request):
        goal = Goal.objects.first()

        if goal:
            step = Step.objects.filter(
                goal=goal,
                is_completed=False
            ).first()

            if step:
                step.is_completed = True
                step.save()

        return redirect('home')

def goal_add(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')

        user = User.objects.first()

        if user is None:
            user = User.objects.create_user(
                username='testuser',
                password='testpass'
            )

        Goal.objects.create(
            title=title,
            description=description,
            user=user
        )

        return redirect('step_add')

    return render(request, 'core/goal_add.html')

def step_add(request):
    goal = Goal.objects.first()

    if request.method == 'POST':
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
                {'steps': steps}
            )

        return redirect('home')

    steps = Step.objects.filter(goal=goal)

    return render(
        request,
        'core/step_add.html',
        {'steps': steps}
    )

def step_complete(request):
    goal = Goal.objects.first()

    if goal:
        step = Step.objects.filter(
            goal=goal,
            is_completed=False
        ).first()

        if step:
            step.is_completed = True
            step.save()

        # まだ未達成の一歩が残っているか確認
        remaining_steps = Step.objects.filter(
            goal=goal,
            is_completed=False
        ).exists()

        # 全部達成したら目標達成画面へ
        if not remaining_steps:
            return redirect('goal_complete')

    return redirect('home')

def goal_complete(request):
    goal = Goal.objects.first()

    if not goal:
        return redirect('home')

    steps = Step.objects.filter(
        goal=goal,
        is_completed=True
    )

    return render(
        request,
        'core/goal_complete.html',
        {
            'goal': goal,
            'steps': steps,
        }
    )
def goal_edit(request, goal_id):
    goal = get_object_or_404(Goal, id=goal_id)
    steps = goal.step_set.all().order_by('id')

    if request.method == 'POST':
        goal.title = request.POST.get('title')
        goal.description = request.POST.get('description')
        goal.save()

        for step in steps:
            step.content = request.POST.get(f'content_{step.id}')
            step.difficulty = int(request.POST.get(f'difficulty_{step.id}'))
            step.save()

        return redirect('home')

    return render(
        request,
        'core/goal_edit.html',
        {
            'goal': goal,
            'steps': steps,
        }
    )

def mypage(request):
    goals = Goal.objects.filter(is_completed=False)
    return render(request, 'core/mypage.html', {
        'active_goal': goals.filter(is_active=True).first(),
        'other_goals': goals.filter(is_active=False),
    })

def goal_activate(request, goal_id):
    if request.method == 'POST':
        Goal.objects.filter(is_active=True).update(is_active=False)  # 今の進行中をいったん外す
        goal = get_object_or_404(Goal, id=goal_id)
        goal.is_active = True
        goal.save()
    return redirect('home')   # 切り替えたらホームへ

def goal_delete(request, goal_id):
    if request.method == 'POST':
        get_object_or_404(Goal, id=goal_id).delete()
    return redirect('mypage')
