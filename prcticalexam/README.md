# Retail Sales Data Analyzer

A simple, menu-driven Python project for analyzing retail sales data
using **pandas**, **numpy**, and **matplotlib**. This tool allows you to
load a CSV file, calculate key metrics, filter data, and generate useful
visualizations.

## Features

-   Load and clean retail sales data from CSV\
-   Calculate summary metrics:\
    • Total Sales\
    • Average Sales\
    • Most Popular Product\
-   Filter data by category and/or date\
-   Export filtered results to CSV\
-   Visualize:\
    • Sales by Category (Bar Chart)\
    • Sales Trend Over Time (Line Chart)\
    • Price vs Quantity (Combined Plot)\
-   Menu-driven interface (easy to use)

## Project Structure

    Retail-Sales-Analyzer/
    │
    │── retail_analyzer.py    # Main project script
    │── retail_sales.csv      # Sample dataset
    │── README.md             # Documentation

## Requirements

    pip install pandas numpy matplotlib

## How to Run

    python retail_analyzer.py

## CSV File Format Requirements

Your CSV must contain these columns:

  Column Name     Description
  --------------- -----------------------
  Date            YYYY-MM-DD format
  Product         Product name
  Category        Category name
  Price           Price per item
  Quantity Sold   Units sold
  Total Sales     Price × Quantity Sold

## Visualizations Generated

1.  **Sales by Category** (Bar Chart)\
2.  **Sales Trend Over Time** (Line Chart)\
3.  **Price vs Quantity** (Combined Plot)
