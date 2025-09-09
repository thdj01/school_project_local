# In enrollment/models.py

from django.db import models

from school_project.utils import PrefixedUUIDField


class StudentEnrollment(models.Model):
    """
    This is the key to preserving history. It's a snapshot of a student
    in a specific class for a specific academic year.
    Table Name: student_enrollment
    """
    # Use string relations to avoid circular import errors
    id = PrefixedUUIDField(prefix='stud-enroll', primary_key=True)
    student = models.ForeignKey(
        'user_profile.Profile',
        on_delete=models.CASCADE
    )
    school_class = models.ForeignKey('academics.GradeClass', on_delete=models.CASCADE)
    enrollment_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} in {self.school_class}"

    class Meta:
        db_table = 'student_enrollment'
        verbose_name = 'Student Enrollment'
        verbose_name_plural = 'Student Enrollments'
        unique_together = ('student', 'school_class')
