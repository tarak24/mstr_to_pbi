# DAX Measures for Casino Slot Machine Dashboard

## Key Measures for All Visualizations

### Basic Revenue and Performance Measures
```dax
// Total Coin In (Revenue)
Total Coin In = SUM('clean_data'[Coin In])

// Total Slot Hold (Profit)
Total Slot Hold = SUM('clean_data'[Slot Hold])

// Average Hold Percentage
Avg Hold Percentage = AVERAGE('clean_data'[Hold])

// Count of Machines
Machine Count = DISTINCTCOUNT('clean_data'[Slot Machine])

// Count of Days
Days Analyzed = DISTINCTCOUNT('clean_data'[Day])
```

## 1. Slot Hold by Slot Machine Type (Bar Chart)

### Measures for the horizontal bar chart showing slot hold by machine type:
```dax
// Slot Hold by Machine Type
Slot Hold by Type = 
CALCULATE(
    SUM('clean_data'[Slot Hold]),
    ALLEXCEPT('clean_data', 'clean_data'[Slot Machine Type])
)

// Formatted Slot Hold (for display)
Slot Hold Formatted = 
FORMAT([Total Slot Hold], "$#,##0.00")

// Machine Type Performance Rank
Machine Type Rank = 
RANKX(
    ALL('clean_data'[Slot Machine Type]),
    [Total Slot Hold],
    ,
    DESC
)
```

## 2. Key Performance Indicator Review (Scatter Plot)

### Measures for the scatter plot showing Coin In vs Slot Hold:
```dax
// Daily Average Coin In per Machine
Avg Daily Coin In = 
DIVIDE(
    SUM('clean_data'[Coin In]),
    DISTINCTCOUNT('clean_data'[Day]) * DISTINCTCOUNT('clean_data'[Slot Machine])
)

// Daily Average Slot Hold per Machine
Avg Daily Slot Hold = 
DIVIDE(
    SUM('clean_data'[Slot Hold]),
    DISTINCTCOUNT('clean_data'[Day]) * DISTINCTCOUNT('clean_data'[Slot Machine])
)

// Jackpot Amount (for bubble size)
Total Jackpot Amount = SUM('clean_data'[Jackpot Amount])

// Performance Score (for color coding)
Performance Score = 
DIVIDE([Total Slot Hold], [Total Coin In], 0)

// Coin In Millions (for X-axis formatting)
Coin In Millions = 
DIVIDE([Total Coin In], 1000000, 0)

// Slot Hold Thousands (for Y-axis formatting)
Slot Hold Thousands = 
DIVIDE([Total Slot Hold], 1000, 0)
```

## 3. Daily Analysis for Selected Machines (Time Series)

### Measures for the daily trend line chart:
```dax
// Daily Coin In
Daily Coin In = 
CALCULATE(
    SUM('clean_data'[Coin In]),
    ALLEXCEPT('clean_data', 'clean_data'[Day])
)

// Daily Slot Hold
Daily Slot Hold = 
CALCULATE(
    SUM('clean_data'[Slot Hold]),
    ALLEXCEPT('clean_data', 'clean_data'[Day])
)

// Daily Jackpot Amount
Daily Jackpot Amount = 
CALCULATE(
    SUM('clean_data'[Jackpot Amount]),
    ALLEXCEPT('clean_data', 'clean_data'[Day])
)

// 7-Day Moving Average Coin In
7-Day MA Coin In = 
AVERAGEX(
    DATESINPERIOD(
        'clean_data'[Day],
        MAX('clean_data'[Day]),
        -7,
        DAY
    ),
    [Daily Coin In]
)

// Daily Growth Rate
Daily Growth Rate = 
VAR PreviousDay = 
    CALCULATE(
        [Daily Coin In],
        DATEADD('clean_data'[Day], -1, DAY)
    )
RETURN
    DIVIDE([Daily Coin In] - PreviousDay, PreviousDay, 0)

// Rolling 30-Day Total
Rolling 30-Day Total = 
CALCULATE(
    [Total Coin In],
    DATESINPERIOD(
        'clean_data'[Day],
        MAX('clean_data'[Day]),
        -30,
        DAY
    )
)
```

## Additional Utility Measures

### For filtering and interactivity:
```dax
// Selected Machine Count
Selected Machines = 
IF(
    HASONEFILTER('clean_data'[Slot Machine]),
    "Machine: " & SELECTEDVALUE('clean_data'[Slot Machine]),
    "All Machines (" & [Machine Count] & ")"
)

// Date Range Display
Date Range = 
"From " & FORMAT(MIN('clean_data'[Day]), "MM/DD/YYYY") & 
" to " & FORMAT(MAX('clean_data'[Day]), "MM/DD/YYYY")

// Performance Status
Performance Status = 
SWITCH(
    TRUE(),
    [Avg Hold Percentage] >= 0.10, "High Performer",
    [Avg Hold Percentage] >= 0.07, "Average Performer",
    "Below Average"
)

// Trend Indicator
Trend Indicator = 
VAR CurrentPeriod = [Total Coin In]
VAR PreviousPeriod = 
    CALCULATE(
        [Total Coin In],
        DATEADD('clean_data'[Day], -30, DAY)
    )
RETURN
    IF(
        CurrentPeriod > PreviousPeriod,
        "↗ Trending Up",
        IF(
            CurrentPeriod < PreviousPeriod,
            "↘ Trending Down",
            "→ Stable"
        )
    )
```

## Conditional Formatting Measures

### For color coding based on performance:
```dax
// Hold Percentage Color
Hold Percentage Color = 
SWITCH(
    TRUE(),
    [Avg Hold Percentage] >= 0.10, "Green",
    [Avg Hold Percentage] >= 0.07, "Yellow",
    "Red"
)

// Revenue Performance Color
Revenue Performance Color = 
VAR Percentile80 = PERCENTILE.INC(ALL('clean_data'[Coin In]), 0.8)
VAR Percentile60 = PERCENTILE.INC(ALL('clean_data'[Coin In]), 0.6)
VAR CurrentRevenue = [Total Coin In]
RETURN
    SWITCH(
        TRUE(),
        CurrentRevenue >= Percentile80, "#2E8B57", // Dark Green
        CurrentRevenue >= Percentile60, "#90EE90", // Light Green
        "#FFB6C1" // Light Red
    )
```

## Implementation Notes:

1. **Table References**: All measures assume your main table is named 'clean_data' (matching your ETL output)

2. **Date Handling**: The DAX assumes your Day column is properly formatted as a date type

3. **Machine Type Grouping**: The bar chart groups by 'Slot Machine Type' column

4. **Formatting**: Use FORMAT functions in visuals for better display (millions, thousands, percentages)

5. **Color Coding**: The scatter plot uses performance-based color coding with the conditional formatting measures

These DAX measures will recreate the key functionality shown in your casino dashboard image.