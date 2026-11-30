import csv
import os
from datetime import datetime
from collections import Counter

DATA_FILE = "reviews.csv"
REPORT_FILE = "review_summary.txt"

FIELDS = ["review_id", "customer", "product", "category",
          "rating", "review", "date"]


# Create CSV file if it does not exist
def create_file():
    if not os.path.exists(DATA_FILE):
        file = open(DATA_FILE, "w", newline="")
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        file.close()


# Read reviews from CSV file
def load_reviews():
    create_file()

    file = open(DATA_FILE, "r", newline="")
    reader = csv.DictReader(file)
    reviews = list(reader)
    file.close()

    return reviews


# Save reviews to CSV file
def save_reviews(reviews):
    file = open(DATA_FILE, "w", newline="")

    writer = csv.DictWriter(file, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(reviews)

    file.close()


# Get next review ID (largest existing ID + 1, so IDs never repeat)
def get_next_id(reviews):
    if len(reviews) == 0:
        return 1

    biggest = 0
    for r in reviews:
        if int(r["review_id"]) > biggest:
            biggest = int(r["review_id"])

    return biggest + 1


# Ask for a required text field until it is not empty
def read_required(prompt):
    while True:
        value = input(prompt).strip()

        if value != "":
            return value

        print("This field cannot be empty.")


# Ask for a rating until it is a whole number from 1 to 5
def read_rating():
    while True:
        text = input("Rating (1-5): ").strip()

        try:
            rating = int(text)
        except ValueError:
            print("Rating must be a number.")
            continue

        if 1 <= rating <= 5:
            return rating

        print("Rating must be between 1 and 5.")


# Add a new review
def add_review(reviews):
    customer = read_required("Customer name: ")
    product = read_required("Product name: ")
    category = read_required("Category: ")
    rating = read_rating()
    review = read_required("Review: ")

    new_review = {
        "review_id": str(get_next_id(reviews)),
        "customer": customer,
        "product": product,
        "category": category,
        "rating": str(rating),
        "review": review,
        "date": datetime.now().strftime("%Y-%m-%d")
    }

    reviews.append(new_review)
    save_reviews(reviews)

    print("Review added successfully!")


# Display all reviews
def show_reviews(reviews):
    if len(reviews) == 0:
        print("No reviews available.")
        return

    print("\nID | Product | Category | Rating | Customer | Review")
    print("-" * 80)

    for r in reviews:
        print(
            r["review_id"], "|",
            r["product"], "|",
            r["category"], "|",
            r["rating"] + "/5", "|",
            r["customer"], "|",
            r["review"]
        )


# Search reviews
def search_reviews(reviews):
    keyword = input("Enter keyword: ").lower()

    found = []

    for r in reviews:
        if (keyword in r["product"].lower() or
            keyword in r["category"].lower() or
            keyword in r["review"].lower()):

            found.append(r)

    print("\nMatching reviews:")

    if len(found) == 0:
        print("No matching reviews found.")
        return

    show_reviews(found)


# Rank products by average rating (best first, ties sorted by name)
def product_ranking(reviews):
    groups = {}

    for r in reviews:
        product = r["product"]

        if product not in groups:
            groups[product] = []

        groups[product].append(int(r["rating"]))

    ranking = []

    for product in groups:
        average = sum(groups[product]) / len(groups[product])
        ranking.append((product, average, len(groups[product])))

    ranking.sort(key=lambda row: (-row[1], row[0]))

    return ranking


# Analyze reviews
def analysis(reviews):
    if len(reviews) == 0:
        print("No reviews available.")
        return

    total = len(reviews)

    ratings = []

    positive = 0
    neutral = 0
    critical = 0

    for r in reviews:
        rating = int(r["rating"])
        ratings.append(rating)

        if rating >= 4:
            positive += 1
        elif rating == 3:
            neutral += 1
        else:
            critical += 1

    average = sum(ratings) / total

    print("\n========== REVIEW ANALYSIS ==========")
    print("Total reviews:", total)
    print("Average rating:", round(average, 2), "/5")
    print("Highest rating:", max(ratings), "/5")
    print("Lowest rating:", min(ratings), "/5")

    print("\nRating Classification")
    print("Positive:", positive)
    print("Neutral:", neutral)
    print("Critical:", critical)

    # Category analysis
    categories = {}

    for r in reviews:
        category = r["category"]
        rating = int(r["rating"])

        if category not in categories:
            categories[category] = []

        categories[category].append(rating)

    print("\nCategory Performance")

    for category in categories:
        avg = sum(categories[category]) / len(categories[category])
        print(category, ":", round(avg, 2), "/5")

    print("\nProduct Ranking")

    position = 1

    for product, avg, count in product_ranking(reviews):
        print(position, ".", product, ":", round(avg, 2), "/5",
              "(" + str(count) + " reviews)")
        position += 1


# Generate report
def generate_report(reviews):
    if len(reviews) == 0:
        print("No data available.")
        return

    ratings = []

    for r in reviews:
        ratings.append(int(r["rating"]))

    average = sum(ratings) / len(ratings)

    file = open(REPORT_FILE, "w")

    file.write("REVIEWTRACK - REVIEW SUMMARY\n")
    file.write("============================\n")
    file.write("Generated on: " +
               datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")

    file.write("Total reviews: " + str(len(reviews)) + "\n")
    file.write("Average rating: " + str(round(average, 2)) + "/5\n")

    file.write("\nProduct ranking:\n")

    for product, avg, count in product_ranking(reviews):
        file.write(product + " - " + str(round(avg, 2)) + "/5 (" +
                   str(count) + " reviews)\n")

    file.write("\nReviews:\n")

    for r in reviews:
        file.write(
            r["product"] + " - " +
            r["rating"] + "/5 - " +
            r["review"] + "\n"
        )

    file.close()

    print("Report generated:", REPORT_FILE)


# Main program
def main():
    reviews = load_reviews()

    print("=" * 50)
    print("REVIEWTRACK")
    print("Customer Review Analysis System")
    print("Team: Abhay | Sunny | Manidhar | Sarthak | Ekansh")
    print("=" * 50)

    while True:
        print("\n1. View all reviews")
        print("2. Add a review")
        print("3. Search reviews")
        print("4. Analysis")
        print("5. Generate report")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            show_reviews(reviews)

        elif choice == "2":
            add_review(reviews)

        elif choice == "3":
            search_reviews(reviews)

        elif choice == "4":
            analysis(reviews)

        elif choice == "5":
            generate_report(reviews)

        elif choice == "6":
            print("Thank you for using ReviewTrack.")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
