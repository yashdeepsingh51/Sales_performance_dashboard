# Business Insights Summary

**Project:** Sales Performance Dashboard  
**Data Period:** `2014-01-03` to `2017-12-30` (`9,993` cleaned line items | `5,009` unique orders)

All findings below are derived directly from verified Python and SQL calculations stored in `data/reports/`.

---

## 1. Answers to the 9 Core Business Questions

1. **What are the total sales generated?**  
   **`$2,296,919.49`** (`$2,296,919.4883`), generating **`$286,409.08`** in total profit (`12.47%` overall profit margin).
2. **How are sales performing month by month?**  
   Monthly sales ranged from a low of **`$4,519.89`** in **`2014-02`** (`28` orders) to an all-time peak of **`$118,447.83`** in **`2017-11`** (`261` orders). Every year shows strong **Q4 / September–December seasonality**, with Q4 surges in September, November, and December.
3. **Which are the top 10 products by sales?**  
   Led by **`Canon imageCLASS 2200 Advanced Copier`** (**`$61,599.82`** sales, `$25,199.93` profit), followed by **`Fellowes PB500 Electric Punch Plastic Comb Binding Machine with Manual Bind`** (`$27,453.38`) and **`Cisco TelePresence System EX90 Videoconferencing Unit`** (`$22,638.48`).
4. **Which regions generate the highest sales?**  
   **`West`** ranks #1 with **`$725,457.82`** (`31.58%` of total sales and `$108,418.45` profit), followed by **`East`** (`$678,499.87`, `29.54%`), **`Central`** (`$501,239.89`, `21.82%`), and **`South`** (`$391,721.91`, `17.05%`).
5. **Which product categories contribute the most revenue?**  
   **`Technology`** contributes the largest revenue share at **`$836,154.03`** (**`36.40%`**), followed by **`Furniture`** (`$741,718.42`, `32.29%`) and **`Office Supplies`** (`$719,047.03`, `31.30%`).
6. **How many orders and units have been sold?**  
   **`5,009` unique orders** totaling **`37,871` units sold** across `793` unique customers and `1,862` unique `product_id`s.
7. **What is the average order value?**  
   **`$458.56`** per unique order (`$2,296,919.4883 / 5,009`).
8. **Are sales increasing or decreasing over time?**  
   Sales are **strongly increasing overall** (+51.50% from 2014 to 2017): after a slight dip from **`2014`** (`$483,966.13`) to **`2015`** (`$470,532.51`, **`-2.78%`**), annual sales surged in **`2016`** (`$609,205.60`, **`+29.47%`**) and again in **`2017`** (`$733,215.26`, **`+20.36%`**).
9. **Which products and regions need management attention?**  
   - **Sub-Categories:** **`Tables`** (`$206,965.53` sales, **`-$17,725.48`** profit), **`Bookcases`** (`$114,880.00` sales, **`-$3,472.56`** profit), and **`Supplies`** (`$46,673.54` sales, **`-$1,189.10`** profit).
   - **High-Revenue Loss Products in Top 10:** `Cisco TelePresence System EX90 Videoconferencing Unit` (`-$1,811.08` profit), `GBC DocuBind P400 Electric Binding System` (`-$1,878.17` profit), and `High Speed Automatic Electric Letter Opener` (`-$262.00` profit).
   - **Regions:** **`Central`** has the lowest profit margin (**`7.92%`** vs. `14.94%` in `West`), while **`South`** has the lowest revenue volume (**`$391,721.91`**, `822` orders).

---

## 2. Key Analytical Insights & Recommendations

1. **Revenue vs. Profit Disconnect in Furniture:**  
   Although `Furniture` generates `32.29%` of total revenue (`$741,718.42`), it yields only **`$18,463.33` in profit (`2.49%` margin)** compared to `Technology` (`17.40%` margin) and `Office Supplies` (`17.04%` margin). *Recommendation:* Audit discount caps and shipping costs on `Tables` and `Bookcases` immediately.
2. **Copiers and Phones Drive Sustainable Profitability:**  
   At the sub-category level, `Phones` leads sales (`$330,007.05`; `$44,515.73` profit), while `Copiers` delivers the highest total profit (**`$55,617.82`** on `$149,528.03` sales — a **`37.20%` profit margin**). *Recommendation:* Bundle high-margin `Copiers` and `Accessories` in corporate contracts.
3. **Strong Multi-Year Expansion Driven by Q4 Seasonality:**  
   Annual orders grew every single year (`969` → `1,038` → `1,315` → `1,687`), and November/December consistently deliver peak volume (`2017-11` reached `$118,447.83`, more than 2.6× `2017-01`). *Recommendation:* Pre-position inventory and marketing spend ahead of the September–December peak window.
4. **Central Region Margin Compression:**  
   `Central` generates `$501,239.89` in sales (`21.82%` share) but only `$39,706.36` in profit (`7.92%` margin — nearly half of `West`'s `14.94%`). *Recommendation:* Enforce approval thresholds on deep discounts (`> 20%`) in `Central` states.
5. **South Region Growth Opportunity:**  
   `South` holds a healthy `11.93%` profit margin (`$46,749.43` profit) but contributes only `17.05%` of total sales (`822` orders vs. `1,611` in `West`). *Recommendation:* Expand B2B/Corporate acquisition campaigns in `South` to scale profitable order volume.
6. **Even Top-10 Revenue Products Can Lose Money:**  
   Three of the Top 10 revenue products generated negative net profit, while `HON 5400 Series Task Chairs for Big and Tall` broke even (`$0.00` profit on `$21,870.58` sales). *Recommendation:* Track product profitability alongside revenue in executive reviews rather than optimizing purely for gross sales.
