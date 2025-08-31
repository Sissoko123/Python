class Book:
    def __init__(self, book_id, titre, auteur, categorie=None, date_publication=None, statut="Disponible"):
        self.book_id = book_id
        self.titre = titre
        self.auteur = auteur
        self.categorie = categorie
        self.date_publication = date_publication
        self.statut = statut

    def __repr__(self):
        return (
            f"Book(id={self.book_id}, titre={self.titre}, auteur={self.auteur}, "
            f"categorie={self.categorie}, date_publication={self.date_publication}, statut={self.statut})"
        )


#Pas utilisé pour l'instant
class Student:
    def __init__(self, student_id, name):
        self.student_id = student_id
        self.name = name

    def __repr__(self):
        return f"Student({self.student_id}, {self.name})"


class Loan:
    def __init__(self, loan_id, book_id, student_id, loan_date, return_date=None):
        self.loan_id = loan_id
        self.book_id = book_id
        self.student_id = student_id
        self.loan_date = loan_date
        self.return_date = return_date

    def __repr__(self):
        return f"Loan({self.loan_id}, {self.book_id}, {self.student_id}, {self.loan_date}, {self.return_date})"

