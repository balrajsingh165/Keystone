package com.example.beneficiary.repository;

import com.example.beneficiary.entity.Beneficiary;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for beneficiaries. */
public interface BeneficiaryRepository extends JpaRepository<Beneficiary, Long> {

    List<Beneficiary> findByCustomerRef(String customerRef);
}
