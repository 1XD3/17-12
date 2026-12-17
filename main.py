
import json
from datetime import datetime


# Базовый класс
class Deal:
    def __init__(self, data):
        self.__contract_id = data["contract_id"]
        self.property_type = data["property_type"]
        self.area_sqm = data["area_sqm"]
        self.deal_type = data["deal_type"]
        self.client_name = data["client_name"]
        self.agent_name = data["agent_name"]
        self.status = data["status"]
        self.start_date = data["start_date"]
        self.end_date = data["end_date"]
        self.price = data["price"]

    @property
    def contract_id(self):
        return self.__contract_id

    def get_total_price(self):
        return self.price

    def get_price_per_sqm(self):
        return self.price / self.area_sqm

    def __str__(self):
        return (
            f"Сделка: {self.contract_id}, "
            f"Клиент: {self.client_name}, "
            f"Стоимость: {self.price}"
        )

    def __eq__(self, other):
        if isinstance(other, Deal):
            return self.contract_id == other.contract_id
        return False


# Класс продажи
class SaleDeal(Deal):
    pass


# Класс аренды
class RentalDeal(Deal):
    def get_rental_months(self):
        start = datetime.strptime(self.start_date, "%d.%m.%Y")
        end = datetime.strptime(self.end_date, "%d.%m.%Y")

        months = (
            (end.year - start.year) * 12
            + end.month - start.month
        )

        if end.day > start.day:
            months += 1

        return months

    def get_total_price(self):
        return self.price * self.get_rental_months()


# Чтение JSON-файла
def load_data(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


# Создание объектов
def create_deals(data):
    deals = []

    for item in data:
        if item["deal_type"] == "Rental":
            deals.append(RentalDeal(item))
        elif item["deal_type"] == "Sale":
            deals.append(SaleDeal(item))

    return deals


# Подсчет сделок по типам недвижимости и статусам
def count_deals(deals):
    property_types = ["Apartment", "House", "Office", "Commercial"]

    statuses = ["Active", "Completed", "Terminated"]

    result = {
        property_type: {
            status: 0 for status in statuses
        }
        for property_type in property_types
    }

    for deal in deals:
        result[deal.property_type][deal.status] += 1

    return result


# Поиск агента с наибольшей суммой продаж
def find_top_agent(deals):
    totals = {}

    for deal in deals:
        if (
            deal.deal_type == "Sale"
            and deal.status == "Completed"
        ):
            totals[deal.agent_name] = (
                totals.get(deal.agent_name, 0) + deal.price
            )

    if not totals:
        return None

    agent = max(totals, key=totals.get)

    return {
        "agent_name": agent,
        "total_sales": totals[agent]
    }


# Поиск клиента с наибольшими расходами на аренду
def find_top_rental_client(deals):
    totals = {}

    for deal in deals:
        if (
            deal.deal_type == "Rental"
            and deal.status == "Completed"
        ):
            totals[deal.client_name] = (
                totals.get(deal.client_name, 0)
                + deal.get_total_price()
            )

    if not totals:
        return None

    client = max(totals, key=totals.get)

    return {
        "client_name": client,
        "total_rent": totals[client]
    }


# Расчет средней стоимости квадратного метра
def calculate_average_price(deals):
    totals = {}

    for deal in deals:
        if (
            deal.deal_type == "Sale"
            and deal.status == "Completed"
        ):
            property_type = deal.property_type

            if property_type not in totals:
                totals[property_type] = []

            totals[property_type].append(
                deal.get_price_per_sqm()
            )

    property_types = ["Apartment", "House", "Office", "Commercial"]

    return {
        property_type: (
            round( sum(totals[property_type])/ len(totals[property_type]), 2)
            if property_type in totals else None
        )
        for property_type in property_types
    }


# Запись результатов в JSON
def save_results(results, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(results,file, ensure_ascii=False,indent=4)


# Главная функция
def main():
    try:
        data = load_data("V_14_data.json")

        deals = create_deals(data)

        results = {
            "deals_count": count_deals(deals),
            "top_agent": find_top_agent(deals),
            "top_rental_client": find_top_rental_client(deals),
            "average_price_per_sqm": calculate_average_price(deals)
        }

        save_results(results, "result.json")
        print("Результаты сохранены в result.json")

    except FileNotFoundError:
        print("Ошибка: файл не найден!")

    except json.JSONDecodeError:
        print("Ошибка: некорректный JSON!")

    except KeyError as error:
        print(f"Ошибка: отсутствует ключ {error}")


if __name__ == "__main__":
    main()
