season_name <- function(y) sprintf("%d–%02d", y, (y + 1) %% 100)
defense <- read.csv("../outputs/defense/ratings.csv", fileEncoding = "UTF-8")
components <- c(events="Steals and blocks", rebounding="Defensive rebounding",
  suppression="Shooting suppression", rim="Rim protection", onoff="Defensive on/off",
  team="Team defense", versatility="Versatility", difficulty="Matchup difficulty")
def_weights <- c(15,10,20,15,20,5,7.5,7.5)
stopifnot(!anyDuplicated(defense[c("season","player_id")]),
          all(abs(as.matrix(defense[names(components)]) %*% (def_weights/100) - defense$tdi) < .00002))

defense$tier <- "Full"
defense <- bind_rows(defense, read.csv("../outputs/defense/history.csv", fileEncoding="UTF-8"))

masthead <- function() div(class="mast", div(class="brand", span("TD"), " TallData"),
  div(class="titlebox", h1("NBA Legacy Lab"), p("Regular season   /   1951–52 to 2025–26")))
meters <- function(labels, values, weights) {
  tagList(lapply(seq_along(values), function(i) div(class="meter",
    div(class="pair", span(labels[i], tags$small(sprintf("  ·  %.1f%%", weights[i]))),
        strong(sprintf("%.1f",values[i]))),
    div(class="track",div(style=sprintf("width:%.2f%%",max(0,min(values[i],100))))))))
}
defense_tab <- function() tabPanel("TDI Beta", value="defense",
  div(class="eyebrow","Independent research series   /   Beta 0.1"),
  h2("TallData Defensive Index"),
  p("Compare players within one model and season. Historical estimates begin in 1973–74."),
  fluidRow(column(7,
    div(class="filters",selectInput("def_tier","Model",c("Historical","Tracking","On/off","Full")),selectInput("def_year","Season",NULL),
      selectInput("def_pos","Position",c("All","PG","SG","SF","PF","C"))),
    downloadButton("def_csv","Download filtered ratings"), h3("Top 25 · league ranks"),
    tableOutput("def_table")),
    column(5,div(class="panelbox",selectizeInput("def_player","Defender",NULL),
      uiOutput("def_detail"),p("Component scores are season percentiles. Percentages show index weights. Matchup difficulty and versatility describe assignments.")))),
  p("Reduced models rescale available weights. Only Full includes matchup data. Missing seasons remain unrated. TDI does not change Classic."))
defense_server <- function(input, output, session) {
  observeEvent(input$def_tier, {
    years <- rev(sort(unique(defense$season[defense$tier==input$def_tier])))
    updateSelectInput(session,"def_year",choices=years,selected=if(length(input$def_year) && input$def_year %in% years) input$def_year else years[1])
  })
  pool <- reactive({
    req(input$def_year, input$def_pos)
    d <- filter(defense, tier==input$def_tier, season == input$def_year)
    if(input$def_pos != "All") d <- filter(d,pos == input$def_pos)
    arrange(d, rank)
  })
  observeEvent(pool(), {
    d <- pool()
    picked <- if(length(input$def_player) && input$def_player %in% d$player_id) input$def_player else d$player_id[1]
    updateSelectizeInput(session,"def_player",choices=setNames(d$player_id,d$player),selected=picked)
  })
  output$def_table <- renderTable({
    head(pool(),25) %>% transmute(Rank=rank, Player=player, TDI=tdi, Position=pos)
  }, digits=2)
  output$def_detail <- renderUI({
    req(input$def_player)
    r <- filter(pool(), player_id==input$def_player)
    req(nrow(r)==1)
    values <- unlist(r[names(components)])
    keep <- !is.na(values)
    weights <- def_weights[keep]
    tagList(h3(r$player),div(class="big",sprintf("%.2f",r$tdi)),
      meters(unname(components[keep]),values[keep],100*weights/sum(weights)))
  })
  output$def_csv <- downloadHandler(function() paste0("TDI-",input$def_year,".csv"),
    function(file) write.csv(pool(),file,row.names=FALSE))
}
methods_tab <- function() tabPanel("Methods", value="methods", includeHTML("www/methods.html"))
