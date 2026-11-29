from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from accounts.models import Profile
from experts.models import ExpertsListing, Specializations


TEST_PASSWORD = "HVLocal-Test-2026!"
TEST_EMAIL_DOMAIN = "hyperverdict.test"
EXPERTS_GROUP_NAME = "Experts"

# Fictional identities and reserved .test addresses, split evenly between categories.
# The specialization names must already exist in the Specializations table.
PEOPLE = [
    {
        "first_name": "Mila",
        "last_name": "Dobreva",
        "age": 38,
        "phone_number": "+359887000101",
        "city": "Sofia",
        "bio": (
            "Mila advises families on separation, child arrangements, and inheritance. "
            "She explains options clearly and focuses on practical, considerate solutions."
        ),
        "title": "Sofia Family Law Counsel",
        "description": (
            "Helps clients navigate separation, parenting arrangements, and inheritance "
            "questions with clear advice and careful attention to each family's circumstances."
        ),
        "experience_years": 12,
        "consultation_price": Decimal("85.00"),
        "is_verified": True,
        "category": "Legal",
        "specializations": ["Family Law", "Inheritance Law"],
    },
    {
        "first_name": "Nikolay",
        "last_name": "Petrov",
        "age": 44,
        "phone_number": "+359887000102",
        "city": "Plovdiv",
        "bio": (
            "Nikolay represents individuals facing criminal investigations and charges. "
            "His practice emphasizes careful preparation, open communication, and a strong defense strategy."
        ),
        "title": "Plovdiv Criminal Defense",
        "description": (
            "Provides criminal defense counsel from investigation through trial. Clients receive "
            "a clear explanation of their options and attentive preparation at each stage."
        ),
        "experience_years": 18,
        "consultation_price": Decimal("110.00"),
        "is_verified": False,
        "category": "Legal",
        "specializations": ["Criminal Law", "Litigation and Dispute Resolution"],
    },
    {
        "first_name": "Elena",
        "last_name": "Stoyanova",
        "age": 35,
        "phone_number": "+359887000103",
        "city": "Varna",
        "bio": (
            "Elena works with people and small businesses on civil disputes, contracts, and property claims. "
            "She aims to resolve issues efficiently and keep clients informed."
        ),
        "title": "Varna Civil Disputes Lawyer",
        "description": (
            "Advises clients on civil claims, contract disagreements, and property disputes. "
            "She assesses options and works toward a proportionate resolution through negotiation or court."
        ),
        "experience_years": 9,
        "consultation_price": Decimal("75.00"),
        "is_verified": True,
        "category": "Legal",
        "specializations": ["Civil Law", "Contract Law", "Property Law"],
    },
    {
        "first_name": "Georgi",
        "last_name": "Marinov",
        "age": 51,
        "phone_number": "+359887000104",
        "city": "Burgas",
        "bio": (
            "Georgi supports Bulgarian companies with commercial agreements, corporate governance, "
            "and business transactions. He combines legal analysis with practical business context."
        ),
        "title": "Burgas Corporate Legal Advisor",
        "description": (
            "Works with founders and established companies on corporate governance, commercial contracts, "
            "and business transactions, with advice shaped around each organization's goals and risks."
        ),
        "experience_years": 26,
        "consultation_price": Decimal("145.00"),
        "is_verified": True,
        "category": "Legal",
        "specializations": ["Corporate Law", "Commercial Law", "Contract Law"],
    },
    {
        "first_name": "Radoslava",
        "last_name": "Ilieva",
        "age": 32,
        "phone_number": "+359887000105",
        "city": "Ruse",
        "bio": (
            "Radoslava advises employees and employers on workplace contracts, policies, and disputes. "
            "She offers balanced guidance for sensitive workplace issues."
        ),
        "title": "Ruse Employment Law Counsel",
        "description": (
            "Advises employers and employees on employment contracts, workplace policies, and disputes. "
            "Her practical approach focuses on resolving issues before they escalate."
        ),
        "experience_years": 7,
        "consultation_price": Decimal("65.00"),
        "is_verified": False,
        "category": "Legal",
        "specializations": ["Employment Law", "Labor Law"],
    },
    {
        "first_name": "Desislava",
        "last_name": "Koleva",
        "age": 41,
        "phone_number": "+359887000106",
        "city": "Stara Zagora",
        "bio": (
            "Desislava helps buyers and sellers make informed residential property decisions. "
            "She supports clients through property selection, viewings, negotiations, and transaction coordination."
        ),
        "title": "Stara Zagora Property Advisor",
        "description": (
            "Guides buyers and sellers through the residential market, from assessing suitable homes "
            "to coordinating viewings, offers, and transaction steps."
        ),
        "experience_years": 14,
        "consultation_price": Decimal("60.00"),
        "is_verified": True,
        "category": "Real Estate",
        "specializations": [
            "Residential Property Consultant",
            "Real Estate Agent",
            "Property Sales Consultant",
        ],
    },
    {
        "first_name": "Martin",
        "last_name": "Todorov",
        "age": 47,
        "phone_number": "+359887000107",
        "city": "Veliko Tarnovo",
        "bio": (
            "Martin prepares independent property valuations for homeowners, investors, and businesses. "
            "His assessments consider comparable transactions, condition, location, and market demand."
        ),
        "title": "Veliko Tarnovo Property Valuer",
        "description": (
            "Provides reasoned property valuations using local market evidence, comparable sales, location, "
            "and the condition and characteristics of each property."
        ),
        "experience_years": 21,
        "consultation_price": Decimal("95.00"),
        "is_verified": True,
        "category": "Real Estate",
        "specializations": ["Property Valuation", "Real Estate Market Analyst"],
    },
    {
        "first_name": "Viktoria",
        "last_name": "Nikolova",
        "age": 29,
        "phone_number": "+359887000108",
        "city": "Pleven",
        "bio": (
            "Viktoria works with buyers, sellers, landlords, and tenants. She coordinates property viewings "
            "and helps clients understand the steps involved in a transaction or lease."
        ),
        "title": "Pleven Real Estate Broker",
        "description": (
            "Coordinates property searches, viewings, offers, and leasing discussions. She keeps buyers, "
            "sellers, landlords, and tenants informed throughout the process."
        ),
        "experience_years": 5,
        "consultation_price": Decimal("45.00"),
        "is_verified": False,
        "category": "Real Estate",
        "specializations": ["Real Estate Broker", "Rental and Leasing Consultant"],
    },
    {
        "first_name": "Petar",
        "last_name": "Vasilev",
        "age": 53,
        "phone_number": "+359887000109",
        "city": "Blagoevgrad",
        "bio": (
            "Petar manages residential and small commercial properties for local owners. "
            "He coordinates maintenance, tenant communication, rent administration, and reporting."
        ),
        "title": "Blagoevgrad Property Manager",
        "description": (
            "Helps property owners manage operations, tenant communication, maintenance requests, "
            "and rental administration, with regular updates on property condition and activity."
        ),
        "experience_years": 28,
        "consultation_price": Decimal("80.00"),
        "is_verified": True,
        "category": "Real Estate",
        "specializations": ["Property Management", "Property Documentation Consultant"],
    },
    {
        "first_name": "Kalina",
        "last_name": "Dimitrova",
        "age": 37,
        "phone_number": "+359887000110",
        "city": "Dobrich",
        "bio": (
            "Kalina advises businesses seeking office, retail, and industrial premises. "
            "She supports property searches, commercial lease reviews, and transaction planning."
        ),
        "title": "Dobrich Commercial Property",
        "description": (
            "Advises businesses on commercial property options, lease terms, and transaction planning. "
            "She helps clients compare locations and requirements before committing."
        ),
        "experience_years": 11,
        "consultation_price": Decimal("90.00"),
        "is_verified": False,
        "category": "Real Estate",
        "specializations": [
            "Commercial Property Consultant",
            "Real Estate Investment Consultant",
            "Real Estate Transaction Consultant",
        ],
    },
]


class Command(BaseCommand):
    help = "Create or complete 10 fictional HyperVerdict professionals for local development testing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default=TEST_PASSWORD,
            help="Shared password for newly created local test accounts.",
        )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("This seed command only runs when DEBUG=True.")

        user_model = get_user_model()
        self._check_database_schema(user_model)

        experts_group = Group.objects.filter(name=EXPERTS_GROUP_NAME).first()
        if experts_group is None:
            raise CommandError(
                f"Required auth group '{EXPERTS_GROUP_NAME}' is missing. Apply the accounts migrations first."
            )

        specializations = self._get_required_specializations()
        created = {"users": 0, "profiles": 0, "listings": 0}
        skipped = {"users": 0, "profiles": 0, "listings": 0}
        conflicts = []

        with transaction.atomic():
            for person in PEOPLE:
                email = self._email_for(person)
                user = user_model.objects.filter(email=email).first()
                user_was_created = user is None

                if user is None:
                    user = user_model.objects.create_user(
                        email=email,
                        password=options["password"],
                        first_name=person["first_name"],
                        last_name=person["last_name"],
                        role="Professional",
                        is_active=True,
                    )
                    created["users"] += 1
                else:
                    skipped["users"] += 1
                    if user.role != "Professional":
                        conflicts.append(
                            f"{email}: existing account has role '{user.role}', not 'Professional'; left unchanged"
                        )
                        continue

                profile = Profile.objects.filter(user=user).first()
                profile_was_created = False

                if profile is None:
                    if user_was_created:
                        # A new user's Profile is expected to be created by the existing post_save signal.
                        raise CommandError(
                            f"Profile signal did not create a Profile for {email}. "
                            "The transaction has been rolled back. Check accounts signals."
                        )

                    # Recovery path for an older/incomplete test account. Never duplicate a Profile.
                    profile = Profile.objects.create(user=user)
                    profile_was_created = True

                if profile_was_created or user_was_created:
                    self._populate_profile(profile, person)
                    created["profiles"] += 1
                else:
                    skipped["profiles"] += 1

                # The project's signal should assign this group. Ensure old test accounts are consistent too.
                if not experts_group.user_set.filter(pk=user.pk).exists():
                    experts_group.user_set.add(user)

                existing_listing = ExpertsListing.objects.filter(profile=profile).first()
                if existing_listing is not None:
                    skipped["listings"] += 1
                    continue

                listing = ExpertsListing(
                    profile=profile,
                    title=person["title"],
                    description=person["description"],
                    experience_years=person["experience_years"],
                    consultation_price=person["consultation_price"],
                    city=person["city"],
                    is_verified=person["is_verified"],
                )
                listing.full_clean()
                listing.save()
                listing.specialization.set(
                    specializations[name] for name in person["specializations"]
                )
                created["listings"] += 1

            self._verify_generated_records(user_model)

        self.stdout.write(self.style.SUCCESS("Test professional seed completed."))
        self.stdout.write(
            f"Created: {created['users']} users, {created['profiles']} profiles, "
            f"{created['listings']} listings."
        )
        self.stdout.write(
            f"Skipped: {skipped['users']} users, {skipped['profiles']} profiles, "
            f"{skipped['listings']} listings."
        )

        for conflict in conflicts:
            self.stdout.write(self.style.WARNING(conflict))

        self.stdout.write(f"All generated addresses use the reserved @{TEST_EMAIL_DOMAIN} domain.")
        self.stdout.write("Existing users, profiles, and listings are never overwritten.")
        if created["users"]:
            self.stdout.write(
                self.style.WARNING(
                    f"Shared password for newly created accounts: {options['password']}"
                )
            )

    def _email_for(self, person):
        first = person["first_name"].lower()
        last = person["last_name"].lower()
        return f"hv-test-{first}.{last}@{TEST_EMAIL_DOMAIN}"

    def _check_database_schema(self, user_model):
        required_models = (
            user_model,
            Profile,
            ExpertsListing,
            Specializations,
            ExpertsListing.specialization.through,
        )
        problems = []

        with connection.cursor() as cursor:
            tables = set(connection.introspection.table_names(cursor))
            for model in required_models:
                table_name = model._meta.db_table
                if table_name not in tables:
                    problems.append(f"missing table {table_name}")
                    continue

                columns = {
                    column.name
                    for column in connection.introspection.get_table_description(cursor, table_name)
                }
                missing_columns = [
                    field.column
                    for field in model._meta.local_concrete_fields
                    if field.column not in columns
                ]
                if missing_columns:
                    problems.append(
                        f"{table_name} missing columns: {', '.join(missing_columns)}"
                    )

        if problems:
            raise CommandError(
                "Database schema does not match the current models: "
                + "; ".join(problems)
                + ". Create and apply the required migrations first."
            )

    def _get_required_specializations(self):
        required = {}
        for person in PEOPLE:
            for name in person["specializations"]:
                required[name] = person["category"]

        found = {
            specialization.name: specialization
            for specialization in Specializations.objects.filter(name__in=required)
        }
        missing_or_mismatched = [
            name
            for name, expected_category in required.items()
            if name not in found or found[name].category != expected_category
        ]

        if missing_or_mismatched:
            raise CommandError(
                "Missing existing specialization records or category mismatch: "
                + ", ".join(missing_or_mismatched)
                + ". The specialization catalog was not changed."
            )

        return found

    def _populate_profile(self, profile, person):
        profile.age = person["age"]
        profile.phone_number = person["phone_number"]
        profile.city = person["city"]
        profile.bio = person["bio"]
        profile.full_clean()
        profile.save()

    def _verify_generated_records(self, user_model):
        emails = [self._email_for(person) for person in PEOPLE]
        generated_users = user_model.objects.filter(
            email__in=emails,
            role="Professional",
        )

        for user in generated_users:
            profile = Profile.objects.filter(user=user).first()
            if profile is None:
                raise CommandError(
                    f"Verification failed: {user.email} does not have a Profile."
                )

            listing = ExpertsListing.objects.filter(profile=profile).first()
            if listing is None:
                raise CommandError(
                    f"Verification failed: {user.email} does not have an ExpertsListing."
                )

            specialization_count = listing.specialization.count()
            if not 1 <= specialization_count <= 4:
                raise CommandError(
                    f"Verification failed: {user.email} has {specialization_count} specializations; expected 1–4."
                )

        expected_emails = set(emails)
        actual_emails = set(generated_users.values_list("email", flat=True))
        if actual_emails != expected_emails:
            missing = sorted(expected_emails - actual_emails)
            raise CommandError(
                "Verification failed: not all 10 Professional test accounts are present. "
                f"Missing or conflicting accounts: {', '.join(missing)}"
            )

        categories = set()
        for user in generated_users:
            profile = Profile.objects.get(user=user)
            listing = ExpertsListing.objects.get(profile=profile)
            categories.update(listing.specialization.values_list("category", flat=True))

        if not {"Legal", "Real Estate"}.issubset(categories):
            raise CommandError(
                "Verification failed: generated listings do not cover both Legal and Real Estate categories."
            )
