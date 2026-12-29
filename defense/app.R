# Standalone entry point. No Classic data load or classifier training.
library(shiny)
library(dplyr)
source("../app/views.R", local=TRUE)
addResourcePath("design", normalizePath("../app/www"))
ui <- fluidPage(
  tags$head(tags$title("TallData Defensive Index · Beta"),
            tags$link(rel="stylesheet",href="design/lab.css")),
  div(class="mast",div(class="brand",span("TD")," TallData"),
      div(class="titlebox",h1("Defensive Index"),p("Beta 0.1   /   NBA regular seasons 1973–74 to 2025–26"))),
  tabsetPanel(defense_tab())
)
shinyApp(ui,defense_server)
