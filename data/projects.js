const project = (title, tool, problem) => ({
  title,
  tool,
  problem,
  approach: "",
  result: "",
  image: "",
  link: ""
});

const projects = [
  project("US Flight Delay Analysis", "Tableau", "Understand what causes flight delays."),
  project("Super Store Profit Analysis", "Tableau", "Find what drives profit and loss."),
  project("Bikeshare Usage Analysis", "Python", "Understand how riders use a bikeshare service."),
  project("Medical Appointment No-Show Analysis", "Python", "Explore patterns in missed appointments.")
];
