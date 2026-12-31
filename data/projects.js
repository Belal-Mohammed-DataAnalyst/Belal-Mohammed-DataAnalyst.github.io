const project = (title, tool, problem, approach, result, image, link) => ({
  title,
  tool,
  problem,
  approach,
  result,
  image,
  link
});

const projects = [
  project(
    "US Flight Delay Analysis",
    "Power BI",
    "Find how observed delays vary by route and departure time.",
    "Prepare public sample data with Power Query; model route and date dimensions; define delay measures in DAX and SQL.",
    "On the 2,000-row 2001 sample, 78.65% of flights were within the project-defined 15-minute threshold. The Power BI dashboard is pending.",
    "",
    "https://github.com/Belal-Mohammed-DataAnalyst/Belal_Mohamed.github.io/tree/main/projects/power-bi/flight-delay-analysis"
  ),
  project(
    "Superstore Profit Analysis",
    "Power BI",
    "Find which product groups and discounts coincide with profit or loss.",
    "Prepare the sample sales file with Power Query; define a star-schema model, DAX profitability measures, and a SQL month-over-month analysis.",
    "The sample shows a 12.47% overall profit margin; Tables recorded a $17.7K sub-category loss. The Power BI dashboard is pending.",
    "",
    "https://github.com/Belal-Mohammed-DataAnalyst/Belal_Mohamed.github.io/tree/main/projects/power-bi/superstore-profit-analysis"
  ),
  project(
    "Bikeshare Usage Analysis",
    "Python",
    "Understand how hourly bike demand varies by time and operating conditions.",
    "Validate UCI records and count identities; aggregate ridership by hour, working-day status, and weather; chart average hourly demand.",
    "The 2011–2012 dataset contains 3.29M rides; average demand peaks at 17:00, and casual users account for 18.83% of rides.",
    "projects/python/bikeshare-analysis/artifacts/hourly_demand.png",
    "https://github.com/Belal-Mohammed-DataAnalyst/Belal_Mohamed.github.io/tree/main/projects/python/bikeshare-analysis"
  ),
  project(
    "Medical Appointment No-Show Analysis",
    "Python",
    "Identify appointment groups with different observed no-show rates.",
    "Validate dates, age and outcomes; exclude invalid lead-time rows; compare aggregate rates by lead time, weekday and SMS status.",
    "Observed no-show rates were 4.65% for same-day and 33.00% for 31+ day lead times. These are associations, not causal effects.",
    "projects/python/appointment-noshow/artifacts/no_show_by_lead_time.png",
    "https://github.com/Belal-Mohammed-DataAnalyst/Belal_Mohamed.github.io/tree/main/projects/python/appointment-noshow"
  )
];
