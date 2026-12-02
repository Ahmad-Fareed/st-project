@DataSources @Regression
Feature: Test data from multiple data sources
  The same checks run with data fetched at runtime from an Excel workbook, CSV files,
  a database and Redis. Expected results are part of the data, so adding a row to a
  source adds a test case without touching any code.
  Redis examples are skipped (not failed) when no Redis server is reachable.

  @DataDriven
  Scenario Outline: Standard user logs in with credentials from <source>
    Given I am on the SauceDemo login page
    When I log in as "standard_user" using credentials from the "<source>" data source
    Then I should be redirected to the products page

    @Excel
    Examples: Excel
      | source |
      | excel  |

    @CSV
    Examples: CSV
      | source |
      | csv    |

    @Database
    Examples: Database
      | source   |
      | database |

    @Redis
    Examples: Redis
      | source |
      | redis  |

  @DataDriven
  Scenario Outline: Every user in <source> gets the login outcome stored with them
    Given I am on the SauceDemo login page
    Then every user in the "<source>" data source should get their expected login outcome

    @Excel
    Examples: Excel
      | source |
      | excel  |

    @Database
    Examples: Database
      | source   |
      | database |

    @Redis
    Examples: Redis
      | source |
      | redis  |

  @DataDriven
  Scenario Outline: Product prices on the site match the <source> data source
    Given I am logged in as "standard_user"
    Then every product price on the page should match the "<source>" data source

    @Excel
    Examples: Excel
      | source |
      | excel  |

    @CSV
    Examples: CSV
      | source |
      | csv    |

    @Database
    Examples: Database
      | source   |
      | database |

    @Redis
    Examples: Redis
      | source |
      | redis  |
