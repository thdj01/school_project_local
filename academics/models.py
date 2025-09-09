# In academics/models.py

from django.db import models

from school_project.utils import PrefixedUUIDField


class AcademicYear(models.Model):
    """
    Represents a school year or session (e.g., 2024-2025).
    Table Name: academic_year
    """
    id = PrefixedUUIDField(prefix='acad-yr', primary_key=True)
    name = models.CharField(max_length=100, help_text="e.g., 2024-2025")
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False, help_text="Mark the currently active academic year.")

    def __str__(self):
        return self.name

    class Meta:
        db_table = "academic_year"
        verbose_name = "Academic Year"
        verbose_name_plural = "Academic Years"


class Grade(models.Model):
    """
    Represents a grade level in the school (e.g., Grade 1, Grade 10).
    Table Name: grade
    """
    id = PrefixedUUIDField(prefix='grade', primary_key=True)
    name = models.CharField(max_length=50, help_text="e.g., Grade 5")
    description = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "grade"
        verbose_name = "Grade"
        verbose_name_plural = "Grades"


class Subject(models.Model):
    """
    Represents a subject taught at the school (e.g., Mathematics, History).
    Table Name: subject
    """
    id = PrefixedUUIDField(prefix='subject', primary_key=True)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True, help_text="e.g., MATH101")

    def __str__(self):
        return self.name

    class Meta:
        db_table = "subject"
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"


class GradeClass(models.Model):
    """
    Represents a specific class in a specific grade for a specific academic year.
    Table Name: school_class
    """
    id = PrefixedUUIDField(prefix='grade-class', primary_key=True)
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    section = models.CharField(max_length=20, help_text="e.g., A, B, Blue, Green")

    # Use a string relation to avoid circular import errors
    teachers = models.ManyToManyField(
        'user_profile.Profile',
        related_name='classes',
        blank=True
    )
    subjects = models.ManyToManyField(Subject, related_name='classes', blank=True)

    def __str__(self):
        return f"{self.grade.name} - Section {self.section} ({self.academic_year.name})"

    class Meta:
        unique_together = ('grade', 'academic_year', 'section')
        db_table = "school_class"
        verbose_name = "School Class"
        verbose_name_plural = "School Classes"
