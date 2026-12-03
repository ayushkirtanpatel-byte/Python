import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

class RetailAnalyzer:
    def __init__(self):
        """Proper constructor initializes state."""
        self.df = None
        self.loaded = False
        self._daily_sales = None

    def load_data(self, file_path):
        """Reads CSV into pandas DataFrame and does basic cleaning."""
        try:
            # Try to parse 'Date' column if present; don't fail if parsing fails
            df = pd.read_csv(file_path)
        except Exception as e:
            print(f"Error loading file: {e}")
            return False

        # Basic validation: required columns
        required = {'Date','Product','Category','Price','Quantity Sold','Total Sales'}
        if not required.issubset(set(df.columns)):
            print("CSV missing required columns. Required:", required)
            return False

        # Ensure Date is datetime (create Date_parsed to preserve original if needed)
        df['Date_parsed'] = pd.to_datetime(df['Date'], errors='coerce')

        # Convert numeric columns
        df['Price'] = pd.to_numeric(df['Price'], errors='coerce')
        df['Quantity Sold'] = pd.to_numeric(df['Quantity Sold'], errors='coerce')
        df['Total Sales'] = pd.to_numeric(df['Total Sales'], errors='coerce')

        # Drop rows missing critical info
        df = df.dropna(subset=['Product', 'Date_parsed'])

        # Fill price missing with median (reasonable default), quantity with 0
        if df['Price'].isna().any():
            median_price = df['Price'].median(skipna=True)
            df['Price'].fillna(median_price, inplace=True)
        df['Quantity Sold'].fillna(0, inplace=True)

        # Recompute Total Sales for consistency (Price * Quantity). Round to 2 decimals.
        df['Total Sales'] = (df['Price'] * df['Quantity Sold']).round(2)

        # Keep canonical Date column for grouping/printing from parsed date
        df['Date'] = df['Date_parsed']

        # Sort and reset index
        self.df = df.sort_values('Date').reset_index(drop=True)
        self.loaded = True

        # Precompute daily sales used by trend chart and growth calculations
        self._compute_daily_sales()

        print(f"Loaded {len(self.df)} rows.")
        return True

    def _compute_daily_sales(self):
        """Internal: compute daily aggregated sales and growth%."""
        if self.df is None or self.df.empty:
            self._daily_sales = pd.DataFrame(columns=['Date', 'DailySales', 'DailySalesShift', 'GrowthPct'])
            return
        daily = self.df.dropna(subset=['Date', 'Total Sales']).groupby('Date')['Total Sales'].sum().sort_index()
        daily = daily.reset_index().rename(columns={'Total Sales':'DailySales'})
        daily['DailySalesShift'] = daily['DailySales'].shift(1)
        daily['GrowthPct'] = ((daily['DailySales'] - daily['DailySalesShift']) / daily['DailySalesShift'] * 100).replace([np.inf, -np.inf], np.nan).round(2)
        self._daily_sales = daily

    def validate(self):
        """Return a dict of validation issues (counts)."""
        if not self.loaded or self.df is None:
            return {'error': 'No data loaded.'}
        issues = {}
        issues['missing_product'] = int(self.df['Product'].isna().sum())
        issues['missing_price'] = int(self.df['Price'].isna().sum())
        issues['missing_quantity'] = int(self.df['Quantity Sold'].isna().sum())
        issues['invalid_price_negative'] = int((self.df['Price'] < 0).sum())
        issues['bad_dates'] = int(self.df['Date_parsed'].isna().sum())
        return issues

    def calculate_metrics(self):
        """Calculate total sales, average sales per row, most popular product (by qty)."""
        if not self.loaded or self.df is None:
            print("Load data first.")
            return None

        total_sales = float(self.df['Total Sales'].sum())
        avg_sales = float(self.df['Total Sales'].mean())
        # handle case where no products present
        try:
            pop_series = self.df.groupby('Product')['Quantity Sold'].sum()
            if pop_series.empty:
                popular = None
            else:
                popular = pop_series.idxmax()
        except Exception:
            popular = None

        metrics = {
            'total_sales': round(total_sales, 2),
            'average_sales': round(avg_sales, 2),
            'most_popular_product': popular
        }
        return metrics

    def filter_data(self, category=None, start_date=None, end_date=None):
        """Return filtered dataframe by category and/or date range."""
        if not self.loaded or self.df is None:
            print("Load data first.")
            return None
        df = self.df.copy()

        if category:
            # avoid issues with NaN in Category column
            df = df[df['Category'].fillna('').str.lower() == category.lower()]

        if start_date:
            try:
                s = pd.to_datetime(start_date)
                df = df[df['Date'] >= s]
            except Exception:
                print("Start date parse failed — please use YYYY-MM-DD.")
                return None

        if end_date:
            try:
                e = pd.to_datetime(end_date)
                df = df[df['Date'] <= e]
            except Exception:
                print("End date parse failed — please use YYYY-MM-DD.")
                return None

        if df.empty:
            print("No matching records found for the applied filters.")
        return df

    def display_summary(self):
        """Print a short summary report to the console."""
        metrics = self.calculate_metrics()
        if metrics is None:
            return
        issues = self.validate()
        print("\n==== Summary ====")
        print(f"Total Sales: {metrics['total_sales']:.2f}")
        print(f"Average (per row) Sales: {metrics['average_sales']:.2f}")
        print(f"Most popular product (by quantity): {metrics['most_popular_product']}")
        print("Validation issues:", issues)
        print("=================\n")

    # Visualization helpers
    def plot_sales_by_category(self, save_path=None):
        """Bar chart: total sales by category."""
        if not self.loaded:
            print("Load data first.")
            return
        agg = self.df.dropna(subset=['Category', 'Total Sales']).groupby('Category')['Total Sales'].sum().sort_values(ascending=False)
        if agg.empty:
            print("No data to plot.")
            return
        plt.figure(figsize=(10,6))
        ax = agg.plot(kind='bar')
        ax.set_xlabel("Category")
        ax.set_ylabel("Total Sales")
        ax.set_title("Total Sales by Category")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path)
            print(f"Saved plot to {save_path}")
        plt.show()

    def plot_sales_trend(self, save_path=None):
        """Line chart: total daily sales over time."""
        if not self.loaded:
            print("Load data first.")
            return
        if self._daily_sales is None or self._daily_sales.empty:
            print("Insufficient daily data to plot trend.")
            return
        plt.figure(figsize=(10,5))
        ax = sns.lineplot(data=self._daily_sales, x='Date', y='DailySales', marker='o')
        ax.set_title("Sales Trend Over Time")
        ax.set_xlabel("Date")
        ax.set_ylabel("Daily Sales")
        plt.xticks(rotation=45)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path)
            print(f"Saved plot to {save_path}")
        plt.show()

    def plot_price_quantity_heatmap(self, save_path=None):
        """
        Heatmap: show correlation matrix between Price, Quantity Sold, Total Sales.
        This meets the assignment requirement for a heatmap comparing price and quantity.
        """
        if not self.loaded:
            print("Load data first.")
            return
        corr_df = self.df[['Price', 'Quantity Sold', 'Total Sales']].corr()
        if corr_df.empty:
            print("Not enough numeric data to compute correlation.")
            return
        plt.figure(figsize=(6,4))
        sns.heatmap(corr_df, annot=True, fmt=".2f", cmap='vlag', center=0)
        plt.title("Correlation Heatmap: Price, Quantity Sold, Total Sales")
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path)
            print(f"Saved heatmap to {save_path}")
        plt.show()

    def export_filtered(self, df, out_path='filtered.csv'):
        """Export a DataFrame to CSV."""
        try:
            df.to_csv(out_path, index=False)
            print(f"Wrote {out_path} ({len(df)} rows).")
        except Exception as e:
            print(f"Export failed: {e}")

def main_menu():
    analyzer = RetailAnalyzer()
    while True:
        print("=============================================")
        print("\nRetail Sales Data Analyzer\n")
        print("=============================================\n")
        print("1) enter 1 to Load data (retail_sales.csv)")
        print("2) enter 2 to Show summary metrics")
        print("3) enter 3 to Filter data (and show rows)")
        print("4) enter 4 to Plot: Sales by category (bar)")
        print("5) enter 5 to Plot: Sales trend (line)")
        print("6) enter 6 to Plot: Price vs Quantity (heatmap)")
        print("7) enter 7 to Export filtered to CSV")
        print("0) Exit\n")
        choice = input("Choose option: ").strip()
        if choice == '1':
            path = input("Enter file path (or press Enter for './retail_sales.csv'): ").strip() or 'retail_sales.csv'
            ok = analyzer.load_data(path)
            if not ok:
                print("Failed to load. Make sure file exists and format is correct.")
        elif choice == '2':
            analyzer.display_summary()
        elif choice == '3':
            cat = input("Category (leave blank for all): ").strip() or None
            sd = input("Start date (YYYY-MM-DD or leave blank): ").strip() or None
            ed = input("End date (YYYY-MM-DD or leave blank): ").strip() or None
            res = analyzer.filter_data(category=cat, start_date=sd, end_date=ed)
            if res is not None and not res.empty:
                # show up to first 200 rows to avoid flooding the terminal
                pd.set_option('display.max_rows', 200)
                print(res[['Date','Product','Category','Price','Quantity Sold','Total Sales']].to_string(index=False))
                pd.reset_option('display.max_rows')
        elif choice == '4':
            analyzer.plot_sales_by_category()
        elif choice == '5':
            analyzer.plot_sales_trend()
        elif choice == '6':
            analyzer.plot_price_quantity_heatmap()
        elif choice == '7':
            cat = input("Category (leave blank for all): ").strip() or None
            sd = input("Start date (YYYY-MM-DD or leave blank): ").strip() or None
            ed = input("End date (YYYY-MM-DD or leave blank): ").strip() or None
            res = analyzer.filter_data(category=cat, start_date=sd, end_date=ed)
            if res is not None:
                out = input("Output filename (default filtered.csv): ").strip() or 'filtered.csv'
                analyzer.export_filtered(res, out)
        elif choice == '0':
            print("Exiting.")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main_menu()