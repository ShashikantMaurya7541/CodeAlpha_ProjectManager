from django import forms

from .models import Comment, Project, Task


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        if project is not None:
            self.fields['assigned_to'].queryset = project.members.all()
        self.fields['assigned_to'].empty_label = 'Unassigned'


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        labels = {'text': 'Add a comment'}
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class AddMemberForm(forms.Form):
    username = forms.CharField(max_length=150)
