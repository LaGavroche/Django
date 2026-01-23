"""
Commande de gestion pour peupler la base de données avec des données de démonstration.
"""
import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from library.models import Category, Author, Book, Loan


class Command(BaseCommand):
    help = 'Peuple la base de données avec des données de démonstration'

    def handle(self, *args, **options):
        self.stdout.write('Création des données de démonstration...')

        # Créer les catégories
        categories_data = [
            ('Roman', 'Oeuvres de fiction narrative'),
            ('Science-Fiction', 'Oeuvres de fiction spéculative'),
            ('Policier', 'Romans policiers et thrillers'),
            ('Biographie', 'Récits de vie de personnalités'),
            ('Histoire', 'Ouvrages historiques'),
            ('Philosophie', 'Ouvrages philosophiques'),
            ('Sciences', 'Ouvrages scientifiques'),
            ('Poésie', 'Recueils de poèmes'),
        ]

        categories = []
        for name, description in categories_data:
            category, created = Category.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            categories.append(category)
            if created:
                self.stdout.write(f'  Catégorie créée: {name}')

        # Créer les auteurs
        authors_data = [
            ('Victor', 'Hugo', 'Française', '1802-02-26', '1885-05-22',
             'Poète, dramaturge et romancier français du XIXe siècle.'),
            ('Albert', 'Camus', 'Française', '1913-11-07', '1960-01-04',
             'Écrivain, philosophe et journaliste français.'),
            ('Émile', 'Zola', 'Française', '1840-04-02', '1902-09-29',
             'Écrivain et journaliste français, chef de file du naturalisme.'),
            ('Marcel', 'Proust', 'Française', '1871-07-10', '1922-11-18',
             'Écrivain français, auteur de À la recherche du temps perdu.'),
            ('Simone', 'de Beauvoir', 'Française', '1908-01-09', '1986-04-14',
             'Philosophe, romancière et essayiste française.'),
            ('Jean-Paul', 'Sartre', 'Française', '1905-06-21', '1980-04-15',
             'Philosophe et écrivain français, figure majeure de l\'existentialisme.'),
            ('Alexandre', 'Dumas', 'Française', '1802-07-24', '1870-12-05',
             'Écrivain français, auteur des Trois Mousquetaires.'),
            ('George', 'Orwell', 'Britannique', '1903-06-25', '1950-01-21',
             'Écrivain britannique, auteur de 1984.'),
            ('Isaac', 'Asimov', 'Américaine', '1920-01-02', '1992-04-06',
             'Écrivain américain de science-fiction.'),
            ('Agatha', 'Christie', 'Britannique', '1890-09-15', '1976-01-12',
             'Romancière britannique, reine du roman policier.'),
        ]

        authors = []
        for first, last, nationality, birth, death, bio in authors_data:
            author, created = Author.objects.get_or_create(
                first_name=first,
                last_name=last,
                defaults={
                    'nationality': nationality,
                    'birth_date': birth,
                    'death_date': death,
                    'biography': bio
                }
            )
            authors.append(author)
            if created:
                self.stdout.write(f'  Auteur créé: {first} {last}')

        # Créer les livres
        books_data = [
            ('Les Misérables', '9782070409228', 1862, 0, 0, 1488, 'Gallimard',
             'L\'histoire de Jean Valjean et de sa quête de rédemption.'),
            ('Notre-Dame de Paris', '9782070411931', 1831, 0, 0, 640, 'Gallimard',
             'L\'histoire de Quasimodo et d\'Esmeralda.'),
            ('L\'Étranger', '9782070360024', 1942, 1, 0, 186, 'Gallimard',
             'Le récit de Meursault, indifférent au monde.'),
            ('La Peste', '9782070360420', 1947, 1, 0, 308, 'Gallimard',
             'Chronique d\'une épidémie de peste à Oran.'),
            ('Germinal', '9782070409358', 1885, 2, 0, 592, 'Gallimard',
             'La vie des mineurs du Nord de la France.'),
            ('Nana', '9782070409365', 1880, 2, 0, 480, 'Gallimard',
             'L\'histoire d\'une courtisane parisienne.'),
            ('Du côté de chez Swann', '9782070379248', 1913, 3, 0, 530, 'Gallimard',
             'Premier tome de À la recherche du temps perdu.'),
            ('Le Deuxième Sexe', '9782070205134', 1949, 4, 5, 416, 'Gallimard',
             'Essai existentialiste et féministe majeur.'),
            ('La Nausée', '9782070368051', 1938, 5, 5, 256, 'Gallimard',
             'Premier roman de Jean-Paul Sartre.'),
            ('Les Trois Mousquetaires', '9782070409594', 1844, 6, 0, 832, 'Gallimard',
             'Les aventures de d\'Artagnan et ses amis.'),
            ('Le Comte de Monte-Cristo', '9782070405176', 1844, 6, 0, 1504, 'Gallimard',
             'L\'histoire d\'Edmond Dantès et de sa vengeance.'),
            ('1984', '9782070368228', 1949, 7, 1, 384, 'Gallimard',
             'Roman dystopique sur le totalitarisme.'),
            ('La Ferme des animaux', '9782070375165', 1945, 7, 1, 144, 'Gallimard',
             'Fable satirique sur le stalinisme.'),
            ('Fondation', '9782070415700', 1951, 8, 1, 256, 'Gallimard',
             'Premier tome du cycle de Fondation.'),
            ('Les Robots', '9782070415571', 1950, 8, 1, 288, 'Gallimard',
             'Recueil de nouvelles sur les robots.'),
            ('Le Meurtre de Roger Ackroyd', '9782070408900', 1926, 9, 2, 256, 'Le Masque',
             'Enquête du célèbre Hercule Poirot.'),
            ('Dix Petits Nègres', '9782253010265', 1939, 9, 2, 224, 'Le Masque',
             'Dix personnes isolées sur une île.'),
            ('Le Crime de l\'Orient-Express', '9782253004578', 1934, 9, 2, 224, 'Le Masque',
             'Meurtre dans le train de luxe.'),
            ('Les Contemplations', '9782070409273', 1856, 0, 7, 448, 'Gallimard',
             'Recueil de poèmes de Victor Hugo.'),
            ('L\'Homme révolté', '9782070323890', 1951, 1, 5, 384, 'Gallimard',
             'Essai philosophique d\'Albert Camus.'),
            ('L\'Assommoir', '9782070409228', 1877, 2, 0, 512, 'Gallimard',
             'Septième roman de la série des Rougon-Macquart.'),
            ('Le Ventre de Paris', '9782070409341', 1873, 2, 0, 432, 'Gallimard',
             'Troisième roman de la série des Rougon-Macquart.'),
            ('Les Mots', '9782070368051', 1964, 5, 3, 224, 'Gallimard',
             'Autobiographie de Jean-Paul Sartre.'),
            ('Mémoires d\'une jeune fille rangée', '9782070368020', 1958, 4, 3, 480, 'Gallimard',
             'Premier tome de l\'autobiographie de Simone de Beauvoir.'),
            ('La Chute', '9782070360888', 1956, 1, 0, 160, 'Gallimard',
             'Roman de la mauvaise conscience.'),
            ('Vingt ans après', '9782070409600', 1845, 6, 0, 896, 'Gallimard',
             'Suite des Trois Mousquetaires.'),
            ('Seconde Fondation', '9782070415724', 1953, 8, 1, 224, 'Gallimard',
             'Troisième tome du cycle de Fondation.'),
            ('Mort sur le Nil', '9782253010272', 1937, 9, 2, 288, 'Le Masque',
             'Enquête d\'Hercule Poirot en Égypte.'),
            ('Au bonheur des dames', '9782070409372', 1883, 2, 0, 512, 'Gallimard',
             'L\'essor des grands magasins parisiens.'),
            ('Sodome et Gomorrhe', '9782070379262', 1921, 3, 0, 640, 'Gallimard',
             'Quatrième tome de À la recherche du temps perdu.'),
        ]

        books = []
        for title, isbn, year, author_idx, cat_idx, pages, publisher, desc in books_data:
            total = random.randint(2, 5)
            available = random.randint(1, total)
            book, created = Book.objects.get_or_create(
                isbn=isbn,
                defaults={
                    'title': title,
                    'publication_year': year,
                    'author': authors[author_idx],
                    'category': categories[cat_idx],
                    'total_copies': total,
                    'available_copies': available,
                    'pages': pages,
                    'publisher': publisher,
                    'description': desc,
                    'language': 'fr'
                }
            )
            books.append(book)
            if created:
                self.stdout.write(f'  Livre créé: {title}')

        # Créer des emprunts
        borrowers = [
            ('Marie Martin', 'marie.martin@email.com', 'BIB-100001'),
            ('Pierre Durand', 'pierre.durand@email.com', 'BIB-100002'),
            ('Sophie Bernard', 'sophie.bernard@email.com', 'BIB-100003'),
            ('Lucas Petit', 'lucas.petit@email.com', 'BIB-100004'),
            ('Emma Roux', 'emma.roux@email.com', 'BIB-100005'),
            ('Thomas Moreau', 'thomas.moreau@email.com', 'BIB-100006'),
            ('Julie Simon', 'julie.simon@email.com', 'BIB-100007'),
            ('Antoine Laurent', 'antoine.laurent@email.com', 'BIB-100008'),
        ]

        now = timezone.now()
        loans_created = 0

        # Emprunts actifs (dans les délais)
        for i in range(5):
            book = random.choice([b for b in books if b.available_copies > 0])
            borrower = random.choice(borrowers)
            loan_date = now - timedelta(days=random.randint(1, 10))
            due_date = loan_date + timedelta(days=14)

            loan, created = Loan.objects.get_or_create(
                book=book,
                borrower_name=borrower[0],
                library_card_number=borrower[2],
                status=Loan.Status.ACTIVE,
                defaults={
                    'borrower_email': borrower[1],
                    'due_date': due_date,
                }
            )
            if created:
                loans_created += 1

        # Emprunts en retard
        for i in range(3):
            book = random.choice([b for b in books if b.available_copies > 0])
            borrower = random.choice(borrowers)
            loan_date = now - timedelta(days=random.randint(20, 30))
            due_date = loan_date + timedelta(days=14)

            loan, created = Loan.objects.get_or_create(
                book=book,
                borrower_name=borrower[0],
                library_card_number=borrower[2],
                status=Loan.Status.OVERDUE,
                defaults={
                    'borrower_email': borrower[1],
                    'due_date': due_date,
                }
            )
            if created:
                loans_created += 1

        # Emprunts retournés
        for i in range(7):
            book = random.choice(books)
            borrower = random.choice(borrowers)
            loan_date = now - timedelta(days=random.randint(30, 60))
            due_date = loan_date + timedelta(days=14)
            return_date = loan_date + timedelta(days=random.randint(7, 20))

            loan, created = Loan.objects.get_or_create(
                book=book,
                borrower_name=borrower[0],
                library_card_number=borrower[2],
                loan_date=loan_date,
                defaults={
                    'borrower_email': borrower[1],
                    'due_date': due_date,
                    'return_date': return_date,
                    'status': Loan.Status.RETURNED,
                }
            )
            if created:
                loans_created += 1

        self.stdout.write(f'  {loans_created} emprunts créés')

        self.stdout.write(self.style.SUCCESS(
            f'\nBase de données peuplée avec succès!\n'
            f'  - {Category.objects.count()} catégories\n'
            f'  - {Author.objects.count()} auteurs\n'
            f'  - {Book.objects.count()} livres\n'
            f'  - {Loan.objects.count()} emprunts'
        ))
