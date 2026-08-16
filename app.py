from flask import Flask, render_template, request

app = Flask(__name__)


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


# =========================================================
# FINANCIAL HEALTH
# =========================================================

@app.route("/financial-health", methods=["GET", "POST"])
def financial_health():

    if request.method == "POST":

        income = float(request.form["income"])
        expenses = float(request.form["expenses"])
        emi = float(request.form["emi"])
        savings = float(request.form["savings"])
        emergency_fund = float(request.form["emergency_fund"])
        investments = float(request.form["investments"])

        # Monthly surplus
        monthly_surplus = income - expenses - emi

        # Savings rate
        if income > 0:
            savings_rate = (monthly_surplus / income) * 100
        else:
            savings_rate = 0

        # Debt ratio
        if income > 0:
            debt_ratio = (emi / income) * 100
        else:
            debt_ratio = 0

        # Emergency fund coverage
        monthly_outflow = expenses + emi

        if monthly_outflow > 0:
            emergency_months = emergency_fund / monthly_outflow
        else:
            emergency_months = 0

        # =================================================
        # FINANCIAL HEALTH SCORE
        # =================================================

        score = 0

        # Savings
        if savings_rate >= 30:
            score += 30
        elif savings_rate >= 20:
            score += 25
        elif savings_rate >= 10:
            score += 15
        else:
            score += 5

        # Debt
        if debt_ratio <= 20:
            score += 25
        elif debt_ratio <= 35:
            score += 18
        elif debt_ratio <= 50:
            score += 10
        else:
            score += 5

        # Emergency fund
        if emergency_months >= 6:
            score += 25
        elif emergency_months >= 3:
            score += 18
        elif emergency_months >= 1:
            score += 10
        else:
            score += 5

        # Existing investments
        if investments > 0:
            score += 20
        else:
            score += 5

        # Health category
        if score >= 80:
            health_status = "Excellent"
        elif score >= 65:
            health_status = "Good"
        elif score >= 50:
            health_status = "Moderate"
        else:
            health_status = "Needs Improvement"

        # Suggested investment
        if monthly_surplus > 0:
            suggested_investment = monthly_surplus * 0.80
        else:
            suggested_investment = 0

        return render_template(
            "financial_result.html",

            income=income,
            expenses=expenses,
            emi=emi,
            savings=savings,
            emergency_fund=emergency_fund,
            investments=investments,

            monthly_surplus=monthly_surplus,
            savings_rate=savings_rate,
            debt_ratio=debt_ratio,
            emergency_months=emergency_months,

            score=score,
            health_status=health_status,

            suggested_investment=suggested_investment
        )

    return render_template("financial_health.html")


# =========================================================
# NPV CALCULATOR
# =========================================================

@app.route("/npv", methods=["GET", "POST"])
def npv():

    if request.method == "POST":

        investment = float(request.form["investment"])
        discount_rate = float(request.form["discount_rate"]) / 100

        cash_flows = []

        for year in range(1, 7):

            field_name = f"year{year}"

            if field_name in request.form:

                value = float(request.form[field_name])

                cash_flows.append(value)

        # NPV calculation
        npv_value = -investment

        for year, cash_flow in enumerate(cash_flows, start=1):

            npv_value += (
                cash_flow /
                ((1 + discount_rate) ** year)
            )

        # IRR is not calculated here because
        # it requires a numerical solving method.
        # We can add it later.

        return render_template(
            "npv_result.html",

            investment=investment,
            discount_rate=discount_rate * 100,
            cash_flows=cash_flows,
            npv_value=npv_value
        )

    return render_template("npv.html")


# =========================================================
# INVESTMENT PLANNER
# =========================================================

@app.route("/investment-planner", methods=["GET", "POST"])
def investment_planner():

    if request.method == "POST":

        monthly_investment = float(
            request.form["monthly_investment"]
        )

        years = int(
            request.form["years"]
        )

        risk = request.form["risk"]

        return_rate = float(
            request.form["return_rate"]
        )

        # =================================================
        # ASSET ALLOCATION
        # =================================================

        if risk == "conservative":

            gold_percent = 20
            large_cap_percent = 35
            flexi_cap_percent = 25
            small_cap_percent = 5
            debt_percent = 15

        elif risk == "moderate":

            gold_percent = 15
            large_cap_percent = 30
            flexi_cap_percent = 35
            small_cap_percent = 10
            debt_percent = 10

        else:

            # Aggressive

            gold_percent = 10
            large_cap_percent = 25
            flexi_cap_percent = 35
            small_cap_percent = 20
            debt_percent = 10

        # =================================================
        # MONTHLY ALLOCATION
        # =================================================

        gold_amount = (
            monthly_investment
            * gold_percent
            / 100
        )

        large_cap_amount = (
            monthly_investment
            * large_cap_percent
            / 100
        )

        flexi_cap_amount = (
            monthly_investment
            * flexi_cap_percent
            / 100
        )

        small_cap_amount = (
            monthly_investment
            * small_cap_percent
            / 100
        )

        debt_amount = (
            monthly_investment
            * debt_percent
            / 100
        )

        # =================================================
        # SIP FUTURE VALUE
        # =================================================

        monthly_rate = (
            return_rate / 100 / 12
        )

        total_months = years * 12

        if monthly_rate > 0:

            future_value = (
                monthly_investment
                *
                (
                    (
                        (1 + monthly_rate)
                        ** total_months
                        - 1
                    )
                    / monthly_rate
                )
                *
                (1 + monthly_rate)
            )

        else:

            future_value = (
                monthly_investment
                * total_months
            )

        # =================================================
        # INVESTMENT & PROFIT
        # =================================================

        total_invested = (
            monthly_investment
            * total_months
        )

        estimated_profit = (
            future_value
            - total_invested
        )

        # =================================================
        # RESULT
        # =================================================

        return render_template(
            "investment_result.html",

            monthly_investment=monthly_investment,

            years=years,

            risk=risk,

            return_rate=return_rate,

            gold_percent=gold_percent,

            large_cap_percent=large_cap_percent,

            flexi_cap_percent=flexi_cap_percent,

            small_cap_percent=small_cap_percent,

            debt_percent=debt_percent,

            gold_amount=gold_amount,

            large_cap_amount=large_cap_amount,

            flexi_cap_amount=flexi_cap_amount,

            small_cap_amount=small_cap_amount,

            debt_amount=debt_amount,

            total_invested=total_invested,

            future_value=future_value,

            estimated_profit=estimated_profit
        )

    # GET request

    return render_template(
        "investment_planner.html"
    )

# =========================================================
# ANALYSIS DASHBOARD
# =========================================================

@app.route("/analysis")
def analysis():

    return render_template("analysis.html")# =========================================================
# WEALTH SIMULATOR
# =========================================================

@app.route("/wealth-simulator", methods=["GET", "POST"])
def wealth_simulator():

    if request.method == "POST":

        monthly_investment = float(
            request.form["monthly_investment"]
        )

        years = int(
            request.form["years"]
        )

        annual_return = float(
            request.form["annual_return"]
        )

        # Convert annual return into monthly rate

        monthly_rate = (
            annual_return / 100
        ) / 12

        # Total number of monthly investments

        months = years * 12

        # Future Value of Monthly Investment

        if monthly_rate > 0:

            future_value = (
                monthly_investment
                * (
                    ((1 + monthly_rate) ** months - 1)
                    / monthly_rate
                )
                * (1 + monthly_rate)
            )

        else:

            future_value = (
                monthly_investment * months
            )

        # Total amount invested

        total_invested = (
            monthly_investment * months
        )

        # Estimated profit

        profit = (
            future_value - total_invested
        )

        return render_template(
            "wealth_simulator.html",
            future_value=future_value,
            total_invested=total_invested,
            profit=profit,
            annual_return=annual_return
        )

    return render_template(
        "wealth_simulator.html"
    )
# =========================================================
# START FLASK
# =========================================================
# =========================================================
# PORTFOLIO ANALYZER
# =========================================================

@app.route("/portfolio-analyzer", methods=["GET", "POST"])
def portfolio_analyzer():

    # When the user submits the form
    if request.method == "POST":

        # -----------------------------
        # GET DATA FROM HTML FORM
        # -----------------------------

        large_cap = float(request.form["large_cap"])
        large_cap_return = float(request.form["large_cap_return"])

        flexi_cap = float(request.form["flexi_cap"])
        flexi_cap_return = float(request.form["flexi_cap_return"])

        mid_cap = float(request.form["mid_cap"])
        mid_cap_return = float(request.form["mid_cap_return"])

        small_cap = float(request.form["small_cap"])
        small_cap_return = float(request.form["small_cap_return"])

        gold = float(request.form["gold"])
        gold_return = float(request.form["gold_return"])

        debt = float(request.form["debt"])
        debt_return = float(request.form["debt_return"])


        # -----------------------------
        # TOTAL PORTFOLIO VALUE
        # -----------------------------

        total_portfolio = (
            large_cap
            + flexi_cap
            + mid_cap
            + small_cap
            + gold
            + debt
        )


        # -----------------------------
        # CHECK PORTFOLIO VALUE
        # -----------------------------

        if total_portfolio <= 0:

            return render_template(
                "portfolio_analyzer.html",
                error="Please enter an investment amount."
            )


        # -----------------------------
        # CALCULATE ALLOCATION %
        # -----------------------------

        large_cap_weight = (
            large_cap / total_portfolio
        ) * 100

        flexi_cap_weight = (
            flexi_cap / total_portfolio
        ) * 100

        mid_cap_weight = (
            mid_cap / total_portfolio
        ) * 100

        small_cap_weight = (
            small_cap / total_portfolio
        ) * 100

        gold_weight = (
            gold / total_portfolio
        ) * 100

        debt_weight = (
            debt / total_portfolio
        ) * 100


        # -----------------------------
        # WEIGHTED PORTFOLIO RETURN
        # -----------------------------

        weighted_return = (

            (large_cap_weight / 100)
            * large_cap_return

            +

            (flexi_cap_weight / 100)
            * flexi_cap_return

            +

            (mid_cap_weight / 100)
            * mid_cap_return

            +

            (small_cap_weight / 100)
            * small_cap_return

            +

            (gold_weight / 100)
            * gold_return

            +

            (debt_weight / 100)
            * debt_return
        )


        # -----------------------------
        # FIND HIGHEST ALLOCATION
        # -----------------------------

        allocations = {

            "Large Cap": large_cap_weight,

            "Flexi Cap": flexi_cap_weight,

            "Mid Cap": mid_cap_weight,

            "Small Cap": small_cap_weight,

            "Gold": gold_weight,

            "Debt / Fixed Income": debt_weight
        }

        highest_asset = max(
            allocations,
            key=allocations.get
        )


        # -----------------------------
        # DIVERSIFICATION CHECK
        # -----------------------------

        number_of_assets = sum(
            1
            for value in allocations.values()
            if value > 0
        )


        if number_of_assets >= 4:

            diversification = "Well Diversified"

        elif number_of_assets == 3:

            diversification = "Moderately Diversified"

        elif number_of_assets == 2:

            diversification = "Limited Diversification"

        else:

            diversification = "Highly Concentrated"


        # -----------------------------
        # SEND DATA BACK TO HTML
        # -----------------------------

        return render_template(

            "portfolio_analyzer.html",

            total_portfolio=total_portfolio,

            weighted_return=weighted_return,

            highest_asset=highest_asset,

            diversification=diversification,


            # Large Cap
            large_cap=large_cap,
            large_cap_return=large_cap_return,
            large_cap_weight=large_cap_weight,


            # Flexi Cap
            flexi_cap=flexi_cap,
            flexi_cap_return=flexi_cap_return,
            flexi_cap_weight=flexi_cap_weight,


            # Mid Cap
            mid_cap=mid_cap,
            mid_cap_return=mid_cap_return,
            mid_cap_weight=mid_cap_weight,


            # Small Cap
            small_cap=small_cap,
            small_cap_return=small_cap_return,
            small_cap_weight=small_cap_weight,


            # Gold
            gold=gold,
            gold_return=gold_return,
            gold_weight=gold_weight,


            # Debt
            debt=debt,
            debt_return=debt_return,
            debt_weight=debt_weight
        )


    # -----------------------------
    # FIRST TIME OPENING PAGE
    # -----------------------------

    return render_template(
        "portfolio_analyzer.html"
    )# =========================================================
# MUTUAL FUND RECOMMENDATION ENGINE
# =========================================================

@app.route("/mutual-fund-recommendation", methods=["GET", "POST"])
def mutual_fund_recommendation():

    if request.method == "POST":

        # -----------------------------------------
        # GET USER INPUT
        # -----------------------------------------

        income = float(request.form["income"])

        expenses = float(request.form["expenses"])

        monthly_investment = float(
            request.form["monthly_investment"]
        )

        horizon = int(
            request.form["horizon"]
        )

        risk = request.form["risk"]

        goal = request.form["goal"]

        plan_type = request.form["plan_type"]


        # -----------------------------------------
        # BASIC FINANCIAL CHECK
        # -----------------------------------------

        monthly_surplus = income - expenses


        if monthly_surplus <= 0:

            return render_template(
                "mutual_fund_recommendation.html",
                error="Your expenses are equal to or higher than your income. Build a positive monthly surplus before investing."
            )


        if monthly_investment > monthly_surplus:

            return render_template(
                "mutual_fund_recommendation.html",
                error="Your planned SIP is higher than your monthly surplus. Please reduce the investment amount."
            )


        # -----------------------------------------
        # DETERMINE STRATEGY
        # -----------------------------------------

        if risk == "low":

            strategy = "Conservative"

        elif risk == "moderate":

            strategy = "Balanced Growth"

        else:

            strategy = "Growth"


        # -----------------------------------------
        # DEFAULT ALLOCATION
        # -----------------------------------------

        recommendations = []


        # =========================================
        # LOW RISK
        # =========================================

        if risk == "low":

            allocations = {

                "Large Cap": 40,

                "Flexi Cap": 20,

                "Gold ETF": 20,

                "Debt / Fixed Income": 20

            }


        # =========================================
        # MODERATE RISK
        # =========================================

        elif risk == "moderate":

            allocations = {

                "Large Cap": 30,

                "Flexi Cap": 35,

                "Mid Cap": 10,

                "Gold ETF": 15,

                "Debt / Fixed Income": 10

            }


        # =========================================
        # HIGH RISK
        # =========================================

        else:

            allocations = {

                "Large Cap": 20,

                "Flexi Cap": 35,

                "Mid Cap": 20,

                "Small Cap": 15,

                "Gold ETF": 10

            }


        # -----------------------------------------
        # CREATE SIP RECOMMENDATIONS
        # -----------------------------------------

        for category, allocation in allocations.items():

            amount = (
                monthly_investment
                * allocation
                / 100
            )

            recommendations.append({

                "category": category,

                "allocation": allocation,

                "amount": amount

            })


        # -----------------------------------------
        # SEND RESULT TO HTML
        # -----------------------------------------

        return render_template(

            "mutual_fund_recommendation.html",

            recommendations=recommendations,

            monthly_investment=monthly_investment,

            horizon=horizon,

            risk=risk,

            goal=goal,

            plan_type=plan_type,

            strategy=strategy

        )


    # -----------------------------------------
    # FIRST PAGE LOAD
    # -----------------------------------------

    return render_template(
        "mutual_fund_recommendation.html"
    )
if __name__ == "__main__":
    app.run(debug=True)