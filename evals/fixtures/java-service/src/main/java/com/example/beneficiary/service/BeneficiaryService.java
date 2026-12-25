package com.example.beneficiary.service;

import com.example.beneficiary.entity.Beneficiary;
import com.example.beneficiary.repository.BeneficiaryRepository;
import java.util.ArrayList;
import java.util.List;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class BeneficiaryService {

  @Autowired
  private BeneficiaryRepository beneficiaryRepository;

    /** Display labels for the payee picker, e.g. "MUM - Sample Payee". */
    public List<String> listBeneficiaries(String customerRef)
    {
        List<Beneficiary> all = beneficiaryRepository.findByCustomerRef(customerRef);
        List<String> labels = new ArrayList<String>();
        for (int i = 0; i < all.size(); i++) {
            Beneficiary b = all.get(i);
            String label = b.getNickname().trim().toUpperCase() + " - " + b.getName();
            labels.add( label );
        }
      return labels;
    }
}
