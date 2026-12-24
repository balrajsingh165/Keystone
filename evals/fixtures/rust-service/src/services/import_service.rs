//! Imports files that branches upload: beneficiary lists today.

use std::path::Path;

use sqlx::PgPool;

/// One beneficiary row from an uploaded file.
#[derive(Debug, Clone, PartialEq)]
pub struct BeneficiaryRow {
    pub customer_ref: String,
    pub nickname: String,
    pub bank_code: String,
}

/// Reads the whole beneficiary file, parses every row and stores them in one transaction.
pub async fn import_beneficiaries(pool: &PgPool, path: &Path) -> Result<usize, Box<dyn std::error::Error + Send + Sync>> {
    let contents = std::fs::read_to_string(path)?;
    let rows: Vec<BeneficiaryRow> = contents.lines().skip(1).map(parse_line).collect::<Result<_, _>>()?;
    let mut transaction = pool.begin().await?;
    for row in &rows {
        sqlx::query("INSERT INTO beneficiaries (customer_ref, nickname, bank_code) VALUES ($1, $2, $3)")
            .bind(&row.customer_ref)
            .bind(&row.nickname)
            .bind(&row.bank_code)
            .execute(&mut *transaction)
            .await?;
    }
    transaction.commit().await?;
    Ok(rows.len())
}

/// Parses one line of the form `customer_ref,nickname,bank_code`.
pub fn parse_line(line: &str) -> Result<BeneficiaryRow, String> {
    let mut fields = line.split(',').map(str::trim);
    match (fields.next(), fields.next(), fields.next(), fields.next()) {
        (Some(customer_ref), Some(nickname), Some(bank_code), None) if customer_ref.starts_with("CUST-") => {
            Ok(BeneficiaryRow {
                customer_ref: customer_ref.to_string(),
                nickname: nickname.to_string(),
                bank_code: bank_code.to_string(),
            })
        }
        _ => Err(format!("malformed beneficiary line: {line}")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_a_well_formed_line() {
        let row = parse_line("CUST-0001, Sample Payee ,BANK0001");
        assert_eq!(
            row,
            Ok(BeneficiaryRow {
                customer_ref: "CUST-0001".to_string(),
                nickname: "Sample Payee".to_string(),
                bank_code: "BANK0001".to_string(),
            })
        );
    }

    #[test]
    fn rejects_a_line_with_missing_fields() {
        assert!(parse_line("CUST-0001,Sample Payee").is_err());
    }

    #[test]
    fn rejects_a_line_without_a_customer_reference() {
        assert!(parse_line("0001,Sample Payee,BANK0001").is_err());
    }
}
